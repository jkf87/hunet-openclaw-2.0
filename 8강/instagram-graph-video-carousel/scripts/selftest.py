"""Offline regression suite. No credentials or real media required."""
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
import carousel as app
from ig_api import Graph, Stop, upload_url


class Fake(Graph):
    def __init__(self):
        super().__init__('123', 'test_only_' * 4, 'v22.0')
        self.posts = self.n = self.writes = 0
        self.sent = []
        self.lose = self.bad = self.full = self.duplicate = False
        self.pause = False

    def send(self, req, label):
        url = urlsplit(req.full_url)
        assert self.token not in req.full_url
        if req.get_method() == 'POST':
            self.writes += 1
        if url.hostname == 'rupload.facebook.com':
            assert req.get_header('Authorization') == 'OAuth ' + self.token
            assert req.get_header('File_size') == str(len(req.data)) and req.get_header('Offset') == '0'
            self.sent.append(req.data)
            if self.pause:
                self.pause = False
                raise Stop('lost_upload_response')
            return {'success': True}
        assert url.hostname == 'graph.facebook.com'
        assert req.get_header('Authorization') == 'Bearer ' + self.token
        end = url.path.split('/')[-1]
        if req.data is not None:
            form = parse_qs(req.data.decode())
            assert self.token not in req.data.decode()
            if end == 'media_publish':
                assert form['creation_id'] == ['700']
                self.posts += 1
                if self.lose:
                    raise Stop('lost_publish_response')
                return {'id': '800'}
            assert end == 'media'
            if form['media_type'] == ['VIDEO']:
                assert form['is_carousel_item'] == ['true'] and form['upload_type'] == ['resumable']
                self.n += 1
                return {'id': str(self.n), 'uri': 'https://rupload.facebook.com/ig-api-upload/v22.0/' + str(self.n)}
            assert form['media_type'] == ['CAROUSEL']
            assert form['children'] == [','.join(str(i+1) for i in range(self.n))]
            self.caption = form['caption'][0]
            return {'id': '700'}
        if end == '123':
            return {'id': '123', 'username': 'sample'}
        if end == 'content_publishing_limit':
            return {'data': [{'quota_usage': int(self.full), 'config': {'quota_total': 1}}]}
        if end == 'media':
            return {'data': [{'id': '800', 'caption': '안녕🌱'}] if self.duplicate or self.posts else []}
        if end == '800':
            return {'id': end, 'caption': self.caption, 'permalink': 'https://www.instagram.com/p/TEST/',
                    'media_type': 'CAROUSEL_ALBUM', 'children': {'data': [{'media_type': 'IMAGE' if self.bad else 'VIDEO'}] * self.n}}
        return {'status_code': 'PUBLISHED' if self.posts else 'FINISHED'}


class Checks(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.path = self.root / 'job.json'
        self.api = Fake()
        self.folder = self.root / 'instagram'
        self.folder.mkdir()
        self.text = self.root / 'instagram.txt'
        self.text.write_text('안녕🌱\n', encoding='utf-8-sig')
        for i in (2, 1):
            self.add_video(i)

    def add_video(self, i):
        (self.folder / f'{i:02}.mp4').write_bytes(b'0000ftypmoovmdat' + bytes([i]) * 600)

    def execute(self, mode='publish'):
        with contextlib.redirect_stdout(io.StringIO()), app.lock(self.path):
            app.run(self.api, 'sample', *app.bundle(self.root), mode, self.path)

    def test_order_ten_and_recheck(self):
        for i in range(10, 2, -1):
            self.add_video(i)
        self.execute()
        self.execute()
        self.assertEqual([x[-1] for x in self.api.sent], list(range(1, 11)))
        self.assertEqual(self.api.posts, 1)
        self.assertEqual(self.api.caption, '안녕🌱')
        self.assertNotIn(self.api.token, self.path.read_text(encoding='utf-8'))
        self.assertEqual(json.loads(self.path.read_text())['phase'], 'verified')

    def test_no_writes_by_default(self):
        self.execute(None)
        self.execute('status')
        self.assertEqual(self.api.writes, 0)

    def test_account(self):
        with self.assertRaises(Stop):
            self.api.account('not_sample')

    def test_quota(self):
        self.api.full = True
        with self.assertRaises(Stop):
            self.execute()
        self.assertEqual(self.api.writes, 0)

    def test_caption_collision(self):
        self.api.duplicate = True
        with self.assertRaises(Stop):
            self.execute()
        self.assertEqual(self.api.writes, 0)

    def test_bad_upload_link(self):
        for url in ['https://rupload.facebook.com.evil.invalid/ig-api-upload/1',
                    'https://rupload.facebook.com/ig-api-upload/2', 'http://rupload.facebook.com/ig-api-upload/1']:
            with self.assertRaises(Stop):
                upload_url('1', url)

    def test_resume_after_upload(self):
        self.api.pause = True
        with self.assertRaisesRegex(Stop, 'lost_upload'):
            self.execute()
        self.execute()
        self.assertEqual((self.api.n, len(self.api.sent), self.api.posts), (2, 2, 1))

    def test_ambiguous_publish(self):
        self.api.lose = True
        with self.assertRaisesRegex(Stop, 'lost_publish'):
            self.execute()
        with self.assertRaisesRegex(Stop, 'publication_uncertain'):
            self.execute()
        self.assertEqual(self.api.posts, 1)

    @patch('ig_api.time.sleep', return_value=None)
    def test_wrong_media_is_not_success(self, _):
        self.api.bad = True
        with self.assertRaisesRegex(Stop, 'published_but_unverified'):
            self.execute()
        self.api.bad = False
        self.execute('status')
        self.assertEqual(self.api.posts, 1)

    def test_missing_index(self):
        self.add_video(4)
        with self.assertRaisesRegex(Stop, 'missing_index'):
            app.bundle(self.root)

    def test_too_many(self):
        for i in range(3, 12):
            self.add_video(i)
        with self.assertRaisesRegex(Stop, '2_to_10'):
            app.bundle(self.root)

    def test_oversize_text(self):
        self.text.write_text('x'*2201, encoding='utf-8')
        with self.assertRaises(Stop):
            app.bundle(self.root)

    def test_changed_caption_same_files(self):
        self.execute()
        self.text.write_text('changed', encoding='utf-8')
        with self.assertRaisesRegex(Stop, 'different_caption'):
            self.execute()
        self.assertEqual(self.api.posts, 1)

    def test_nested_folder(self):
        self.assertEqual(app.bundle(self.folder), app.bundle(self.root))


if __name__ == '__main__':
    unittest.main(verbosity=2)
