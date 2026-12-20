"""One folder -> one Instagram carousel. Python 3.10+, standard library only."""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import warnings
from contextlib import contextmanager
from ig_api import Graph, Stop, require, mid

HOME = Path(os.environ.get('LOCALAPPDATA') or Path.home() / '.config') / 'InstagramToolkit'
PROFILE = HOME / 'account.json'
SECRET = HOME / '.env'


def emit(stage, **fields):
    print(json.dumps(dict(stage=stage, **fields), ensure_ascii=False), flush=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, obj):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', delete=False) as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


@contextmanager
def lock(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.with_suffix('.lock').open('a+b') as f:
        try:
            if os.name == 'nt':
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Stop('job_already_running') from None
        yield


def name(value):
    value = value.removeprefix('@').lower()
    require(re.fullmatch(r'[a-z0-9_.]{1,30}', value), 'invalid_username')
    return value


def config(args):
    pair = [os.getenv('INSTAGRAM_USER_ID'), os.getenv('INSTAGRAM_USERNAME')]
    if args.setup:
        require(not PROFILE.exists() and not any(pair), 'profile_exists_or_env_active')
        uid, username = args.setup
    elif any(pair):
        require(all(pair), 'set_both_id_and_username')
        uid, username = pair
    else:
        require(PROFILE.is_file(), 'setup_required')
        profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
        uid, username = profile['id'], profile['username']
    uid, username = mid(uid), name(username)
    require(not args.account or name(args.account) == username, 'requested_account_mismatch')
    token = os.getenv('INSTAGRAM_ACCESS_TOKEN', '')
    if not token and SECRET.is_file():
        rows = [line.split('=', 1)[1].strip().strip('\"\'') for line in SECRET.read_text(encoding='utf-8-sig').splitlines() if line.startswith('INSTAGRAM_ACCESS_TOKEN=')]
        require(len(rows) == 1 and rows[0], 'check_local_token_file')
        token = rows[0]
    store = not token and args.setup
    if store:
        require(sys.stdin.isatty(), 'run_setup_in_private_terminal')
        with warnings.catch_warnings():
            warnings.simplefilter('error', getpass.GetPassWarning)
            token = getpass.getpass('Meta Facebook Login token (hidden): ').strip()
    graph = Graph(uid, token, os.getenv('INSTAGRAM_GRAPH_VERSION', 'v22.0'))
    graph.account(username)
    if args.setup:
        quota = graph.quota()
        HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
        if store:
            fd = os.open(SECRET, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write('INSTAGRAM_ACCESS_TOKEN=' + token + '\n')
        with PROFILE.open('x', encoding='utf-8') as f:
            json.dump({'id': uid, 'username': username}, f)
        emit('configured', account=username, quota=quota)
    return graph, username


def read_video(p):
    require(p.is_file() and not p.is_symlink() and 512 < p.stat().st_size <= 100_000_000, 'video_size_or_path: ' + p.name)
    data = p.read_bytes()
    require(data[4:8] == b'ftyp' and b'moov' in data and b'mdat' in data, 'invalid_mp4: ' + p.name)
    return data


def bundle(root, text=None):
    folder = root / 'instagram' if (root / 'instagram').is_dir() else root
    require(folder.is_dir() and not folder.is_symlink(), 'invalid_video_folder')
    caption_file = text or root / 'instagram.txt'
    if not text and not caption_file.exists() and root.name.lower() == 'instagram':
        caption_file = root.parent / 'instagram.txt'
    require(caption_file.is_file() and not caption_file.is_symlink() and caption_file.stat().st_size <= 65536, 'missing_or_invalid_caption')
    caption = caption_file.read_text(encoding='utf-8-sig').strip()
    require(0 < len(caption) <= 2200 and '\x00' not in caption, 'caption_length_or_format')
    numbered = {}
    for p in folder.iterdir():
        if p.suffix.lower() != '.mp4':
            continue
        m = re.match(r'^([0-9]+)(?:[_. -]|$)', p.stem)
        require(m is not None, 'number_mp4_files_from_01')
        index = int(m[1])
        require(index not in numbered, 'duplicate_index')
        numbered[index] = p
    require(2 <= len(numbered) <= 10, 'expected_2_to_10_videos')
    require(sorted(numbered) == list(range(1, len(numbered) + 1)), 'missing_index')
    files = [numbered[i] for i in sorted(numbered)]
    hashes = [digest(read_video(p)) for p in files]
    require(len(set(hashes)) == len(files), 'duplicate_video')
    return files, hashes, caption


def jobpath(uid, hashes):
    return HOME / 'carousel-jobs' / mid(uid) / (digest(''.join(hashes).encode()) + '.json')


def run(api, account, files, hashes, caption, mode, path):
    key = digest(caption.encode('utf-8'))
    state = {'account': api.uid, 'caption_hash': key, 'videos': hashes, 'children': [], 'phase': 'new'}
    if path.exists():
        state = json.loads(path.read_text(encoding='utf-8'))
        require(state['account'] == api.uid and state['videos'] == hashes, 'journal_mismatch')
        require(state['caption_hash'] == key, 'same_videos_different_caption_review_existing_job')
    def mark(phase):
        state['phase'] = phase
        save(path, state)
    def verify(stage):
        pid = mid(state['post'])
        emit('published_id_known', id=pid)
        link = api.verify(pid, caption, len(files))
        state['permalink'] = link
        mark('verified')
        emit(stage, account=account, videos=len(files), permalink=link)
    if state.get('post'):
        return verify('already_verified')
    if state['phase'] == 'publish_pending':
        emit('publish_pending', parent=state['parent'])
        emit('review_only', status=api.status(state['parent']), candidate_ids=api.matches(caption))
        raise Stop('publication_uncertain_do_not_repost')
    if mode == 'status':
        ids = [x['id'] for x in state['children']]
        if state.get('parent'):
            ids.append(state['parent'])
        emit('status', phase=state['phase'], containers=[api.status(x) for x in ids], candidate_ids=api.matches(caption))
        return
    quota = api.quota()
    matches = api.matches(caption)
    emit('preflight', account=account, quota=quota, same_caption_ids=matches, phase=state['phase'])
    require(not matches, 'recent_caption_match_review_before_publishing')
    require(quota['limit'] is None or quota['used'] < quota['limit'], 'quota_exhausted')
    if mode != 'publish':
        return emit('checked_no_upload')
    items = state['children']
    require(len(items) <= len(files), 'journal_mismatch')
    for i, p in enumerate(files):
        if len(items) == i:
            mark('creating_child')
            items.append(api.child())
            mark('child_created')
        item = items[i]
        if item['phase'] == 'created':
            data = read_video(p)
            require(digest(data) == hashes[i], 'input_changed')
            item['phase'] = 'upload_pending'
            mark('upload_pending')
            api.upload(item, data)
            del data
            item['phase'] = 'uploaded'
            mark('uploaded')
        require(item['phase'] in ('upload_pending', 'uploaded', 'ready'), 'bad_child_phase')
        if i == 0 or item['phase'] == 'upload_pending':
            api.ready(item['id'])
            item['phase'] = 'ready'
            mark('processing')
        emit('card', number=i+1, total=len(files), phase=item['phase'])
    for item in items[1:]:
        api.ready(item['id'])
        item['phase'] = 'ready'
        mark('processing')
    if not state.get('parent'):
        mark('creating_parent')
        state['parent'] = api.parent([x['id'] for x in items], caption)
        mark('parent_created')
    api.ready(state['parent'])
    api.account(account)
    require(not api.matches(caption), 'new_caption_match_do_not_repost')
    mark('publish_pending')
    state['post'] = api.publish(state['parent'])
    mark('published')
    verify('verified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path)
    parser.add_argument('--caption', type=Path)
    parser.add_argument('--account')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--setup', nargs=2, metavar=('IG_ID', 'USERNAME'))
    for mode in ('offline', 'status', 'publish'):
        group.add_argument('--' + mode, action='store_const', dest='mode', const=mode)
    args = parser.parse_args()
    if args.setup:
        require(not args.folder and not args.caption, 'setup_takes_no_media')
        config(args)
        return
    require(args.folder, 'folder_required')
    files, hashes, caption = bundle(args.folder, args.caption)
    emit('validated', order=[p.name for p in files], caption_chars=len(caption))
    if args.mode == 'offline':
        return
    api, account = config(args)
    path = jobpath(api.uid, hashes)
    with lock(path):
        run(api, account, files, hashes, caption, args.mode, path)


if __name__ == '__main__':
    try:
        main()
    except Stop as exc:
        emit('stopped', reason=str(exc))
        sys.exit(2)
    except Exception as exc:
        emit('stopped', reason=type(exc).__name__, next='Check settings and --status before retrying')
        sys.exit(3)
