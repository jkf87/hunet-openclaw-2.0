"""Publish numbered JPEG cards as one or more linked Threads carousels. Python 3.10+."""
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
import threads_api as api

HOME = Path(os.getenv('LOCALAPPDATA') or Path.home() / '.config') / 'ThreadsToolkit'


def check(ok, msg):
    if not ok:
        raise api.Issue(msg)


def emit(stage, **info):
    print(json.dumps(dict(stage=stage, **info), ensure_ascii=False), flush=True)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local_token(setup):
    token = os.getenv('THREADS_ACCESS_TOKEN')
    path = HOME / '.env'
    if not token and path.is_file():
        rows = [s.split('=', 1)[1].strip().strip('"\'') for s in path.read_text(encoding='utf-8-sig').splitlines() if s.startswith('THREADS_ACCESS_TOKEN=')]
        check(len(rows) == 1 and rows[0], 'check_local_token_file')
        token = rows[0]
    save = bool(setup and not token)
    if save:
        check(sys.stdin.isatty(), 'run_setup_in_private_terminal')
        with warnings.catch_warnings():
            warnings.simplefilter('error', getpass.GetPassWarning)
            token = getpass.getpass('Threads token (hidden): ').strip()
    check(token and re.fullmatch(r'[a-zA-Z0-9._~+/=-]{20,}', token), 'missing_or_invalid_token')
    return token, save


def identity(token, expected, uid=None):
    check(re.fullmatch(r'[a-z0-9_.]{1,30}', expected), 'invalid_username')
    account = api.graph(token, 'me', 'account', {'fields': 'id,username'})
    actual = api.valid_id(account, 'account')
    check(expected == str(account.get('username', '')).lower() and (not uid or uid == actual), 'account_mismatch')
    return actual


def connect(args):
    profile = HOME / 'account.json'
    username = os.getenv('THREADS_USERNAME')
    uid = os.getenv('THREADS_USER_ID')
    if args.setup:
        check(not profile.exists() and not username, 'profile_exists_or_env_active')
        username = args.setup
    elif not username:
        check(profile.is_file(), 'setup_required')
        cfg = json.loads(profile.read_text(encoding='utf-8-sig'))
        check(not uid or uid == cfg['id'], 'account_mismatch')
        uid, username = cfg['id'], cfg['username']
    username = username.removeprefix('@').lower()
    check(not args.account or args.account.removeprefix('@').lower() == username, 'requested_account_mismatch')
    token, save = local_token(args.setup)
    uid = identity(token, username, uid)
    if args.setup:
        HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
        if save:
            fd = os.open(HOME / '.env', os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write('THREADS_ACCESS_TOKEN=' + token + '\n')
        with profile.open('x', encoding='utf-8') as f:
            json.dump({'username': username, 'id': uid}, f)
        emit('configured', account=username)
    return token, username, uid


def bundle(root):
    folder = root / 'jpeg'
    text = root / 'threads.txt'
    check(folder.is_dir() and not folder.is_symlink() and text.is_file() and not text.is_symlink() and text.stat().st_size < 65536, 'expected_jpeg_folder_and_threads_txt')
    files = [p for p in folder.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg')]
    check(2 <= len(files) <= 20 and all(re.fullmatch('[0-9]{1,3}', p.stem) for p in files), 'expected_2_to_20_numbered_jpegs')
    files.sort(key=lambda p: int(p.stem))
    cards = []
    for i, p in enumerate(files, 1):
        check(int(p.stem) == i and p.is_file() and not p.is_symlink() and 0 < p.stat().st_size < 10_000_000, 'check_image_order_and_size')
        data = p.read_bytes()
        check(data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'), 'invalid_jpeg')
        cards.append(data)
    check(len(set(map(sha, cards))) == len(cards), 'duplicate_image')
    texts = [s.strip() for s in re.split(r'(?m)^[ \t]*---[ \t]*$', text.read_text(encoding='utf-8-sig'))]
    check(all(1 <= len(s) <= 500 for s in texts), 'each_part_needs_1_to_500_characters')
    n, extra = divmod(len(cards), len(texts))
    check(n >= 2, 'each_post_needs_two_or_more_images')
    sizes = [n + int(i < extra) for i in range(len(texts))]
    emit('validated', files=[p.name for p in files], images_per_post=sizes, characters=list(map(len, texts)))
    return cards, texts, sizes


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
            raise api.Issue('job_already_running') from None
        yield


def run(auth, data, mode, allow_host=False, urls=None):
    token, user, uid = auth
    cards, texts, sizes = data
    key = sha(''.join(map(sha, cards)).encode())
    path = HOME / 'carousel-jobs' / uid / (key + '.json')
    with lock(path):
        text_hash = sha(json.dumps(texts).encode())
        state = {'text_hash': text_hash, 'shares': {}, 'items': [], 'parents': [], 'posts': [], 'pending': None}
        if path.exists():
            state = json.loads(path.read_text(encoding='utf-8'))
            check(state['text_hash'] == text_hash, 'same_images_different_text_review_prior_job')

        def save():
            with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf8', delete=False) as f:
                json.dump(state, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(f.name, path)

        def verify(i, pid):
            v = api.verify(token, pid, user, i + 1)
            check(v['mediaType'] == 'CAROUSEL_ALBUM' and v['imageCount'] == sizes[i] and v['permalink'], 'published_but_unverified')
            emit('verified_part', number=i + 1, images=sizes[i], permalink=v['permalink'])

        posts = state['posts']
        emit('account_checked', account=user, published=len(posts), expected=len(texts))
        for i, pid in enumerate(posts):
            verify(i, pid)
        if state['pending']:
            emit('publish_pending', container=state['pending'])
            status = api.graph(token, state['pending'], 'pending', {'fields': 'status'}).get('status')
            recent = api.graph(token, uid + '/threads', 'recent', {'fields': 'id,text', 'limit': 25})['data']
            emit('review_only', status=status, candidates=[api.valid_id(m, 'recent') for m in recent if m.get('text') == texts[len(posts)]])
            raise api.Issue('ambiguous_publish_never_retry')
        if len(posts) == len(texts):
            return emit('already_verified', posts=len(posts))
        if mode != 'publish':
            return emit('checked_no_upload', prepared=len(state['items']))
        check(bool(allow_host) != bool(urls), 'supply_approved_urls_or_explicit_tmpfiles_consent')
        if urls:
            check(len(urls) == len(cards) and len(set(urls)) == len(cards) and all(re.fullmatch(r'https://[a-zA-Z0-9.-]+/[^\s#]+', url) for url in urls), 'expected_one_public_https_image_url_per_card')
        recent = api.graph(token, uid + '/threads', 'recent', {'fields': 'id,text', 'limit': 25})['data']
        check(not any(m.get('text') in texts[len(posts):] for m in recent), 'recent_text_match_review')
        route = 'tmpfiles' if allow_host else sha(json.dumps(urls).encode())
        check(state.setdefault('route', route) == route, 'source_changed_review_job')
        items = state['items']
        for i in range(len(items), len(cards)):
            url = api.image_upload(cards[i], i + 1, state, save) if allow_host else urls[i]
            params = {'media_type': 'IMAGE', 'is_carousel_item': 'true', 'image_url': url}
            items.append(api.valid_id(api.graph(token, uid + '/threads', 'image', params, 'POST'), 'image'))
            save()
        for cid in items[sum(sizes[:len(posts)]):]:
            api.wait_container(token, cid, 'image')
        for i in range(len(posts), len(texts)):
            start = sum(sizes[:i])
            if len(state['parents']) == i:
                params = {'media_type': 'CAROUSEL', 'text': texts[i], 'children': ','.join(items[start:start+sizes[i]])}
                if posts:
                    params['reply_to_id'] = posts[-1]
                parent = api.valid_id(api.graph(token, uid + '/threads', 'carousel', params, 'POST'), 'carousel')
                state['parents'].append(parent)
                save()
            parent = state['parents'][i]
            api.wait_container(token, parent, 'carousel')
            identity(token, user, uid)
            state['pending'] = parent
            save()
            pid = api.valid_id(api.graph(token, uid + '/threads_publish', 'publish', {'creation_id': parent}, 'POST'), 'publish')
            posts.append(pid)
            state['pending'] = None
            save()
            emit('published_id_known', number=i + 1, id=pid)
            verify(i, pid)
        emit('verified', posts=len(posts), images=len(items))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path)
    parser.add_argument('--account')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--setup', metavar='USERNAME')
    for m in ('offline', 'status', 'publish'):
        mode.add_argument('--' + m, action='store_const', const=m, dest='mode')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--allow-tmpfiles', action='store_true')
    source.add_argument('--urls', type=Path)
    args = parser.parse_args()
    if args.setup:
        check(not args.folder and not args.allow_tmpfiles and not args.urls, 'setup_only')
        connect(args)
        return
    check(args.folder, 'folder_required')
    data = bundle(args.folder)
    if args.mode == 'offline':
        return
    urls = args.urls.read_text(encoding='utf-8-sig').splitlines() if args.urls else None
    run(connect(args), data, args.mode, args.allow_tmpfiles, urls)


if __name__ == '__main__':
    try:
        main()
    except api.Issue as ex:
        emit('stopped', reason=str(ex))
        sys.exit(2)
    except Exception as ex:
        emit('stopped', reason=type(ex).__name__, next='Check --status before retry')
        sys.exit(3)
