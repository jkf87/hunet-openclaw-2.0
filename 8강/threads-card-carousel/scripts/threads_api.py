import json
import re
import time
import uuid
from urllib import error, parse, request

GRAPH = 'https://graph.threads.net/v1.0/'
HOST = 'https://tmpfiles.org/api/v1/upload'

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None

client = request.build_opener(NoRedirect())

class Issue(Exception):
    pass


def fetch(req, timeout, label):
    try:
        with client.open(req, timeout=timeout) as res:
            return res.read(1048576)
    except error.HTTPError as ex:
        details = {}
        if req.full_url.startswith(GRAPH):
            try:
                details = json.loads(ex.read(262144)).get('error', {})
            except Exception:
                pass
        code = details.get('code')
        sub = details.get('error_subcode')
        raise Issue(f'{label}: HTTP {ex.code}; Meta code {code}, subcode {sub}') from None
    except (error.URLError, OSError):
        raise Issue(f'{label}: network error; any publish request sent here must be verified before retry') from None


def graph(token, path, label, params=None, method='GET'):
    if not re.fullmatch(r'(?:me|[0-9]+(?:/(?:threads|threads_publish))?)', path):
        raise Issue('unexpected API route')
    payload = dict(params or {})
    if method == 'POST':
        payload['access_token'] = token
    encoded = parse.urlencode(payload)
    url = GRAPH + path
    if method == 'GET':
        req = request.Request(url + '?' + encoded, method=method, headers={'Authorization': 'Bearer ' + token})
    else:
        req = request.Request(url, data=encoded.encode('ascii'), method=method,
                              headers={'Content-Type':'application/x-www-form-urlencoded'})
    raw = fetch(req, 23, label)
    try:
        value = json.loads(raw)
    except (ValueError, UnicodeError):
        raise Issue(f'{label}: invalid API response') from None
    if not isinstance(value, dict) or 'error' in value:
        raise Issue(f'{label}: unexpected API response')
    return value


def image_upload(content, i, state, save):
    label = f'card {i}: temporary upload'
    boundary = uuid.uuid4().hex
    b = boundary.encode('ascii')
    chunks = [f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="card-{i:02}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode('ascii')]
    chunks.extend([content, b'\r\n--' + b + b'--\r\n'])
    header = {'Content-Type':'multipart/form-data; boundary=' + boundary, 'User-Agent':'Mozilla/5.0'}
    req = request.Request(HOST, data=b''.join(chunks), headers=header, method='POST')
    try:
        key = str(i)
        if key not in state['shares']:
            result = json.loads(fetch(req, 35, label))
            if result.get('status') != 'success':
                raise ValueError()
            state['shares'][key] = result['data']['url']
        url = parse.urlsplit(state['shares'][key])
    except (ValueError, TypeError, KeyError, AttributeError):
        raise Issue(f'{label}: temporary host did not return an upload URL') from None
    if url.scheme not in ('http','https') or url.netloc not in ('tmpfiles.org','www.tmpfiles.org') or not re.fullmatch(r'/[A-Za-z0-9_-]+/card-[0-9]{2}\.jpg',url.path,re.I) or url.query or url.fragment:
        raise Issue(f'{label}: invalid temporary JPEG link returned')
    save()
    path = url.path
    share = 'https://tmpfiles.org' + path
    page = fetch(request.Request(share, headers={'User-Agent':'Mozilla/5.0'}), 18, f'card {i} share page').decode('utf-8', errors='replace')
    pattern = r'https://tmpfiles\.org/dl/[0-9]+\.[a-f0-9]+' + re.escape(path) + r'(?=["\x27\s<])'
    signed = re.search(pattern, page)
    if not signed:
        raise Issue(f'card {i}: share page did not provide a signed download link')
    url = signed.group(0)
    try:
        with client.open(request.Request(url, headers={'User-Agent':'Mozilla/5.0','Range':'bytes=0-15'}), timeout=18) as im:
            if im.read(3) != b'\xff\xd8\xff':
                raise Issue(f'card {i}: temporary link did not serve a JPEG')
    except (error.URLError, OSError):
        raise Issue(f'card {i}: temporary link not accessible') from None
    return url


def valid_id(value, label):
    result = str(value.get('id',''))
    if not re.fullmatch(r'[0-9]+', result):
        raise Issue(f'{label}: API returned no valid ID')
    return result


def wait_container(token, container_id, label):
    for _ in range(18):
        res = graph(token, container_id, label, {'fields':'status,error_message'})
        status = res.get('status')
        if status == 'FINISHED':
            return
        if status in ('ERROR', 'EXPIRED', 'PUBLISHED'):
            raise Issue(f'{label}: Meta reported {status}')
        if status not in ('IN_PROGRESS', None):
            raise Issue(f'{label}: unknown container status')
        time.sleep(3)
    raise Issue(f'{label}: media processing did not finish in time')


def verify(token, pid, user, part):
    for i in range(3):
        try:
            meta = graph(token, pid, f'part {part} verification', {'fields':'id,permalink,media_type,children'})
            if str(meta.get('id')) != pid:
                raise Issue('published ID mismatch')
            link = meta.get('permalink') or ''
            if not re.fullmatch(r'https://(?:www\.)?threads\.(?:net|com)/@' + re.escape(user) + r'/post/[A-Za-z0-9_-]+/?', link):
                link = None
            children = meta.get('children')
            if isinstance(children, dict):
                children = children.get('data')
            return {'id':pid, 'permalink':link, 'mediaType':meta.get('media_type'), 'imageCount':len(children) if isinstance(children,list) else None}
        except Issue:
            if i < 2:
                time.sleep(2)
    return {'id':pid, 'permalink':None, 'mediaType':None, 'imageCount':None}
