import csv
import json
import logging
import runpy
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]


def _response(payload):
    response = MagicMock()
    response.status_code = 200
    response.headers = {}
    response.content = b'{}'
    response.text = '{}'
    response.json.return_value = payload
    return response


def _feedback(fid, text):
    return {
        'id': fid,
        'createdDate': '2026-12-10T10:00:00Z',
        'productValuation': 5,
        'text': text,
        'userName': 'Галина',
        'productDetails': {
            'supplierArticle': '80001008',
            'productName': 'Наушники',
        },
        'answer': None,
    }


class MainTest(unittest.TestCase):

    def test_wildberries_dry_run_writes_one_answer(self):
        page = {'data': {'feedbacks': [
            _feedback('stop', 'сплошной брак'),
            _feedback('good', 'всё отлично'),
            _feedback('extra', 'ещё один отзыв'),
        ]}}
        calls = []
        served = False

        def request(method, url, **kwargs):
            nonlocal served
            calls.append((method, url, kwargs.get('headers')))
            if method != 'GET' or 'archive' in url or served:
                return _response({'data': {'feedbacks': []}})
            served = True
            return _response(page)

        session = MagicMock()
        session.request.side_effect = request
        logger = logging.getLogger('source')
        root_logger = logging.getLogger()
        previous_handlers = list(logger.handlers)
        previous_root_handlers = list(root_logger.handlers)
        previous_level = logger.level
        previous_argv = sys.argv
        sys.path.insert(0, str(ROOT))
        try:
            with tempfile.TemporaryDirectory() as work, \
                    patch('source.updaters.update_self') as update_self, \
                    patch('source.api.WildberriesApi.time.sleep'), \
                    patch('requests.Session', return_value=session), \
                    chdir(work):
                Path('answers.json').write_text(json.dumps({
                    'stop_words': ['брак'],
                    'normal': {'5': ['спасибо за отзыв']},
                }, ensure_ascii=False), encoding='utf-8')
                sys.argv = [
                    'main.py',
                    '--wildberries',
                    '--fromlist',
                    '--file', 'answers.json',
                    '--apikey', 'token',
                    '--dry-run',
                    '--csv',
                    '--maxanswers', '1',
                ]
                runpy.run_path(str(ROOT / 'main.py'), run_name='__main__')
                update_self.assert_called_once()
                csv_text = Path('answers.csv').read_text(encoding='utf-8')
            rows = list(csv.reader(csv_text.splitlines(), delimiter='\t'))
            self.assertEqual([('GET', '/api/v1/feedbacks')], [
                (method, url[url.index('/api/v1/feedbacks'):]) for method, url, _headers in calls])
            self.assertEqual('token', calls[0][2]['Authorization'])
            self.assertEqual(1, len(rows))
            self.assertEqual('80001008', rows[0][0])
            self.assertEqual('5', rows[0][1])
            self.assertEqual('Наушники', rows[0][3])
            self.assertEqual('всё отлично', rows[0][4])
            self.assertEqual('спасибо за отзыв', rows[0][5])
            self.assertEqual('wildberries', rows[0][6])
            self.assertNotIn('сплошной брак', csv_text)
            self.assertNotIn('ещё один отзыв', csv_text)
        finally:
            sys.argv = previous_argv
            sys.path.remove(str(ROOT))
            logger.setLevel(previous_level)
            for handler in list(logger.handlers):
                if handler not in previous_handlers:
                    handler.close()
                    logger.removeHandler(handler)
            for handler in list(root_logger.handlers):
                if handler not in previous_root_handlers:
                    handler.close()
                    root_logger.removeHandler(handler)


if __name__ == '__main__':
    unittest.main()
