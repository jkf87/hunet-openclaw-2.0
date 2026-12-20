"""Offline regression tests for Threads. Does not read local tokens or transmit data."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import carousel as c


class Checks(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.caption = self.root / 'threads.txt'
        self.caption.write_text('첫 글\n---\n둘째\n---\n마지막', encoding='utf-8-sig')
        (self.root / 'jpeg').mkdir()
        self.urls = [f'https://example.invalid/{i}.jpg' for i in range(1, 7)]
        for i in reversed(range(1, 7)):
            (self.root / 'jpeg' / f'{i:02}.jpg').write_bytes(b'\xff\xd8\xff' + bytes([i]) + b'\xff\xd9')
        self.parents, self.posts, self.images = [], [], []
        self.lose = self.bad = False
        for ctx in [patch.object(c, 'HOME', self.root), patch.object(c.api, 'graph', self.graph),
                    patch.object(c.api.client, 'open', side_effect=AssertionError('network forbidden')),
                    redirect_stdout(StringIO())]:
            ctx.__enter__()
            self.addCleanup(ctx.__exit__, None, None, None)

    def graph(self, token, path, label, params=None, method='GET'):
        if path == 'me':
            return {'id': '123', 'username': 'demo'}
        if method == 'GET':
            if path.endswith('/threads'):
                return {'data': []}
            if label.endswith('verification'):
                count = len(self.parents[int(path)-101]['children'].split(','))
                return {'id': path, 'media_type': 'CAROUSEL_ALBUM', 'children': {'data': [{}] * (1 if self.bad else count)}, 'permalink': 'https://www.threads.com/@demo/post/' + path}
            return {'status': 'FINISHED'}
        if path == '123/threads_publish':
            self.posts.append(params['creation_id'])
            if self.lose:
                raise c.api.Issue('response_lost')
            return {'id': str(100 + len(self.posts))}
        if params['media_type'] == 'IMAGE':
            self.images.append(params['image_url'])
            return {'id': str(len(self.images))}
        self.parents.append(params)
        return {'id': str(50 + len(self.parents))}

    def run_job(self, mode='publish', urls=True):
        c.run(('fake', 'demo', '123'), c.bundle(self.root), mode, urls=self.urls if urls else None)

    def test_chain_and_recheck(self):
        self.run_job()
        self.run_job()
        self.assertEqual(self.images, self.urls)
        self.assertEqual([p['children'] for p in self.parents], ['1,2', '3,4', '5,6'])
        self.assertEqual([p.get('reply_to_id') for p in self.parents], [None, '101', '102'])
        self.assertEqual(self.posts, ['51', '52', '53'])

    def test_single(self):
        self.caption.write_text('보리', encoding='utf8')
        self.run_job()
        self.assertEqual(len(self.posts), 1)
        self.assertEqual(self.parents[0]['children'], '1,2,3,4,5,6')

    def test_no_consent(self):
        with self.assertRaisesRegex(c.api.Issue, 'consent'):
            self.run_job(urls=False)
        self.assertFalse(self.images)

    def test_check_only(self):
        self.run_job(None)
        self.run_job('status')
        self.assertFalse(self.images or self.posts)

    def test_wrong_user(self):
        with self.assertRaisesRegex(c.api.Issue, 'account_mismatch'):
            c.identity('fake', 'other')

    def test_gap(self):
        (self.root / 'jpeg/02.jpg').unlink()
        with self.assertRaisesRegex(c.api.Issue, 'order'):
            self.run_job()

    def test_ambiguous(self):
        self.lose = True
        with self.assertRaisesRegex(c.api.Issue, 'response_lost'):
            self.run_job()
        with self.assertRaisesRegex(c.api.Issue, 'never_retry'):
            self.run_job()
        self.assertEqual(len(self.posts), 1)

    def test_wrong_count_stops_then_resumes(self):
        self.bad = True
        with self.assertRaisesRegex(c.api.Issue, 'unverified'):
            self.run_job()
        self.assertEqual(len(self.posts), 1)
        self.bad = False
        self.run_job()
        self.assertEqual(self.posts, ['51', '52', '53'])

    def test_no_untrusted_host(self):
        with patch.object(c.api, 'fetch', return_value=b'{"status":"success","data":{"url":"https://tmpfiles.org.invalid/123/card-01.jpg"}}'):
            with self.assertRaisesRegex(c.api.Issue, 'invalid temporary'):
                c.api.image_upload(b'fake', 1, {'shares': {}}, lambda: None)


if __name__ == '__main__':
    main(verbosity=2)
