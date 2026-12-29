import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.append('.')

from source.updaters import need_update, update_self


def _release(tag='v1.6.3', body='исправления', url='https://github.com/G0-G4/ResponseBot/releases/tag/v1.6.3'):
    return {
        'tag_name': tag,
        'body': body,
        'html_url': url,
        'assets': [{
            'name': 'main.exe',
            'browser_download_url': 'https://example.test/main.exe',
        }],
    }


class _Response:
    def __init__(self, payload=None, content=b'', status_code=200):
        self._payload = payload
        self.content = content
        self.status_code = status_code

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f'http {self.status_code}')


class UpdaterTest(unittest.TestCase):

    def test_need_update_compares_numeric_parts(self):
        self.assertTrue(need_update('v1.6.2', 'v1.6.3'))
        self.assertTrue(need_update('v1.6.2', 'v1.7.0'))
        self.assertFalse(need_update('v1.6.2', 'v1.6.2'))
        self.assertFalse(need_update('v1.6.10', 'v1.6.9'))

    @patch('source.updaters.requests.get')
    def test_same_version_does_not_ask(self, get):
        get.return_value = _Response(_release('v1.6.2'))
        with patch('sys.stdout'):
            update_self('v1.6.2')
        self.assertEqual(1, get.call_count)

    @patch('source.updaters.sys.platform', 'darwin')
    @patch('source.updaters.sys.frozen', False, create=True)
    @patch('source.updaters.requests.get')
    def test_non_windows_only_prints_release_info(self, get):
        get.return_value = _Response(_release())
        with patch('sys.stdout') as stdout:
            update_self('v1.6.2')
        text = ''.join(call.args[0] for call in stdout.write.call_args_list)
        self.assertIn('v1.6.3', text)
        self.assertIn('исправления', text)
        self.assertIn('https://github.com/G0-G4/ResponseBot/releases/tag/v1.6.3', text)
        self.assertNotIn('Загрузить обновление?', text)
        self.assertEqual(1, get.call_count)

    @patch('source.updaters.input', return_value='нет')
    @patch('source.updaters.sys.platform', 'win32')
    @patch('source.updaters.sys.frozen', True, create=True)
    @patch('source.updaters.requests.get')
    def test_windows_build_can_decline_download(self, get, _input):
        get.return_value = _Response(_release())
        with patch('sys.stdout'):
            update_self('v1.6.2')
        self.assertEqual(1, get.call_count)

    @patch('source.updaters.input', return_value='да')
    @patch('source.updaters.sys.platform', 'win32')
    @patch('source.updaters.sys.frozen', True, create=True)
    @patch('source.updaters.requests.get')
    def test_windows_build_replaces_exe(self, get, _input):
        get.side_effect = [
            _Response(_release()),
            _Response(content=b'new-exe'),
        ]
        with tempfile.TemporaryDirectory() as directory:
            exe_path = os.path.join(directory, 'main.exe')
            with open(exe_path, 'wb') as exe_file:
                exe_file.write(b'old-exe')
            with patch('source.updaters.sys.executable', exe_path), patch('sys.stdout'):
                update_self('v1.6.2')
            with open(exe_path, 'rb') as exe_file:
                self.assertEqual(b'new-exe', exe_file.read())
            backups = [name for name in os.listdir(directory) if name.startswith('mainv1.6.2_')]
            self.assertEqual(1, len(backups))
            with open(os.path.join(directory, backups[0]), 'rb') as backup:
                self.assertEqual(b'old-exe', backup.read())
            notes = [name for name in os.listdir(directory) if name.startswith('update')]
            self.assertEqual(['updatev1.6.3.txt'], notes)

    @patch('source.updaters.requests.get', side_effect=RuntimeError('нет сети'))
    def test_network_error_does_not_raise(self, _get):
        update_self('v1.6.2')

    @patch('source.updaters.input', return_value='да')
    @patch('source.updaters.sys.platform', 'win32')
    @patch('source.updaters.sys.frozen', True, create=True)
    @patch('source.updaters.requests.get')
    def test_windows_build_without_exe_does_not_download(self, get, _input):
        release = _release()
        release['assets'] = [{
            'name': 'other.zip',
            'browser_download_url': 'https://example.test/other.zip',
        }]
        get.return_value = _Response(release)
        with patch('sys.stdout'):
            update_self('v1.6.2')
        self.assertEqual(1, get.call_count)

    @patch('source.updaters.input', return_value='да')
    @patch('source.updaters.sys.platform', 'win32')
    @patch('source.updaters.sys.frozen', True, create=True)
    @patch('source.updaters.requests.get')
    def test_windows_download_failure_keeps_exe(self, get, _input):
        get.side_effect = [
            _Response(_release()),
            _Response(content=b'nope', status_code=500),
        ]
        with tempfile.TemporaryDirectory() as directory:
            exe_path = os.path.join(directory, 'main.exe')
            with open(exe_path, 'wb') as exe_file:
                exe_file.write(b'old-exe')
            with patch('source.updaters.sys.executable', exe_path), patch('sys.stdout'):
                update_self('v1.6.2')
            with open(exe_path, 'rb') as exe_file:
                self.assertEqual(b'old-exe', exe_file.read())
            self.assertEqual(['main.exe'], os.listdir(directory))
        self.assertEqual(2, get.call_count)


if __name__ == '__main__':
    unittest.main()
