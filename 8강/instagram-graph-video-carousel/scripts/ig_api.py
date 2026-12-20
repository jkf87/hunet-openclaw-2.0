"""Facebook Login only. No redirects; never log request headers or Meta error text."""
import json
import re
import time
from urllib import request, parse, error


class Stop(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Stop(message)


def mid(value):
    value = str(value)
    require(re.fullmatch('[0-9]{1,32}', value), 'invalid_media_id')
    return value


def upload_url(cid, uri):
    pattern = r'https://rupload\.facebook\.com/ig-api-upload/(?:v[0-9]+\.[0-9]+/)?' + mid(cid)
    require(isinstance(uri, str) and re.fullmatch(pattern, uri), 'untrusted_upload_url')
    return uri


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Graph:
    def __init__(self, uid, token, version):
        self.uid = mid(uid)
        require(re.fullmatch(r'v[0-9]+\.[0-9]+', version), 'invalid_version')
        require(re.fullmatch(r'[A-Za-z0-9._~+/=-]{20,}', token), 'missing_or_invalid_token')
        require(not token.startswith('IG'), 'instagram_login_token_not_supported')
        self.root = 'https://graph.facebook.com/' + version + '/'
        self.token = token
        self.client = request.build_opener(NoRedirect())

    def send(self, req, label):
        try:
            with self.client.open(req, timeout=120 if label == 'upload' else 35) as res:
                out = json.loads(res.read(1048576))
        except error.HTTPError as exc:
            details = []
            try:
                data = json.loads(exc.read(65536))['error']
                for key in ('code', 'error_subcode'):
                    if type(data.get(key)) is int:
                        details.append(f'{key}={data[key]}')
            except Exception:
                pass
            raise Stop(f'{label}: HTTP {exc.code} ' + ' '.join(details)) from None
        except (OSError, ValueError, error.URLError):
            raise Stop(label + ': network_or_response_error') from None
        require(isinstance(out, dict) and 'error' not in out, label + ': bad_response')
        return out

    def call(self, path, write=False, **params):
        require(re.fullmatch(r'[0-9]+(?:/(?:media|media_publish|content_publishing_limit))?', path), 'bad_route')
        payload = parse.urlencode(params)
        url = self.root + path + ('' if write else '?' + payload)
        req = request.Request(url, data=payload.encode('ascii') if write else None,
                              headers={'Authorization': 'Bearer ' + self.token})
        return self.send(req, ('POST ' if write else 'GET ') + path.split('/')[-1])

    def account(self, expected):
        obj = self.call(self.uid, fields='id,username')
        require(mid(obj.get('id')) == self.uid and str(obj.get('username', '')).lower() == expected,
                'account_mismatch')

    def quota(self):
        items = self.call(self.uid + '/content_publishing_limit', fields='quota_usage,config').get('data')
        require(isinstance(items, list) and items, 'quota_unavailable')
        used = items[0].get('quota_usage')
        limit = (items[0].get('config') or {}).get('quota_total')
        require(type(used) is int and (limit is None or type(limit) is int), 'quota_unavailable')
        return {'used': used, 'limit': limit}

    def matches(self, caption):
        data = self.call(self.uid + '/media', fields='id,caption', limit=25).get('data')
        require(isinstance(data, list), 'cannot_check_duplicates')
        return [mid(m.get('id')) for m in data if str(m.get('caption', '')).strip() == caption]

    def child(self):
        out = self.call(self.uid + '/media', True, media_type='VIDEO', is_carousel_item='true', upload_type='resumable')
        cid = mid(out.get('id'))
        return {'id': cid, 'uri': upload_url(cid, out.get('uri')), 'phase': 'created'}

    def upload(self, item, content):
        uri = upload_url(item['id'], item['uri'])
        req = request.Request(uri, data=content, headers={'Authorization': 'OAuth ' + self.token,
            'offset': '0', 'file_size': str(len(content)), 'Content-Type': 'application/octet-stream'})
        require(self.send(req, 'upload').get('success') is True, 'upload_unconfirmed')

    def status(self, cid):
        code = self.call(mid(cid), fields='status_code').get('status_code')
        require(code in ('IN_PROGRESS', 'FINISHED', 'PUBLISHED', 'EXPIRED', 'ERROR'), 'unknown_status')
        return code

    def ready(self, cid):
        for i in range(11):
            status = self.status(cid)
            if status == 'FINISHED':
                return
            require(status == 'IN_PROGRESS', 'container_' + status)
            if i < 10:
                time.sleep(30)
        raise Stop('processing_timeout')

    def parent(self, ids, caption):
        require(len(set(ids)) == len(ids) and 2 <= len(ids) <= 10, 'bad_children')
        out = self.call(self.uid + '/media', True, media_type='CAROUSEL',
                        children=','.join(map(mid, ids)), caption=caption)
        return mid(out.get('id'))

    def publish(self, parent):
        return mid(self.call(self.uid + '/media_publish', True, creation_id=mid(parent)).get('id'))

    def verify(self, pid, caption, count):
        for attempt in range(4):
            obj = self.call(mid(pid), fields='id,username,caption,permalink,media_type,children{media_type}')
            kids = obj.get('children', {}).get('data', [])
            link = obj.get('permalink') or ''
            if (str(obj.get('id')) == pid and obj.get('media_type') == 'CAROUSEL_ALBUM'
                    and obj.get('caption') == caption and len(kids) == count
                    and all(k.get('media_type') == 'VIDEO' for k in kids)
                    and re.fullmatch(r'https://(?:www\.)?instagram\.com/(?:p|reel)/[A-Za-z0-9_-]+/?', link)):
                return link
            if attempt < 3:
                time.sleep(4)
        raise Stop('published_but_unverified')
