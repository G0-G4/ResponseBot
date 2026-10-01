import datetime
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.append('.')
import requests

from source.Api import NonRetryableApiError
from source.Bots import Bot
from source.api.WildberriesApi import WildberriesApi, parse_wb_date, WB_HTTP_TIMEOUT


def _recent_date():
    # A fixed date ages out of the archive window (--days) as time passes.
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _feedback(fid, created=None, answered=False):
    created = created or _recent_date()
    item = {
        'id': fid,
        'createdDate': created,
        'productValuation': 5,
        'text': 'ok',
        'userName': 'Галина',
        'productDetails': {
            'supplierArticle': '80001008',
            'productName': 'Наушники'
        },
        'answer': None
    }
    if answered:
        item['answer'] = {'text': 'уже ответили'}
    return item


def _json_response(status, payload, headers=None):
    resp = MagicMock()
    resp.status_code = status
    resp.headers = headers or {}
    resp.text = str(payload)
    resp.content = b'{}' if payload is not None else b''
    resp.json.return_value = payload
    resp.__str__.return_value = f'<Response [{status}]>'
    return resp


class WildberriesApiTest(unittest.TestCase):

    def setUp(self):
        self.sleep_patch = patch('source.api.WildberriesApi.time.sleep')
        self.sleep_patch.start()
        self.addCleanup(self.sleep_patch.stop)

    def _api(self, days=30):
        args = SimpleNamespace(shortsleep=0, days=days, apikey='token')
        api = WildberriesApi(args)
        api.session = MagicMock()
        return api

    def test_unanswered_before_archive(self):
        api = self._api(days=1)
        unanswered = _json_response(200, {'data': {'feedbacks': [_feedback('new-1')]}})
        empty = _json_response(200, {'data': {'feedbacks': []}})
        archive = _json_response(200, {'data': {'feedbacks': [_feedback('old-1')]}})
        api.session.request.side_effect = [unanswered, empty, archive, empty]

        ids = [c.helper_id for c in api.comments()]
        self.assertEqual(ids, ['new-1', 'old-1'])
        first_url = api.session.request.call_args_list[0].args[1]
        self.assertIn('/api/v1/feedbacks', first_url)
        self.assertNotIn('archive', first_url)

    def test_days_zero_skips_archive(self):
        api = self._api(days=0)
        unanswered = _json_response(200, {'data': {'feedbacks': []}})
        api.session.request.return_value = unanswered

        list(api.comments())
        urls = [call.args[1] for call in api.session.request.call_args_list]
        self.assertTrue(all('archive' not in url for url in urls))

    def test_429_retries_then_succeeds(self):
        api = self._api(days=0)
        too_many = _json_response(429, {'detail': 'Limited'}, headers={'X-Ratelimit-Retry': '0'})
        ok = _json_response(200, {'data': {'feedbacks': []}})
        api.session.request.side_effect = [too_many, ok]

        list(api.comments())
        self.assertEqual(api.session.request.call_count, 2)

    def test_429_without_data_does_not_keyerror(self):
        api = self._api(days=0)
        too_many = _json_response(429, {'detail': 'Limited by global limiter'})
        api.session.request.return_value = too_many

        with self.assertRaises(Exception) as ctx:
            list(api.comments())
        self.assertNotIn('data', str(ctx.exception).lower() or 'x')
        self.assertIn('429', str(ctx.exception))


class ParseWbDateTest(unittest.TestCase):

    def test_accepts_old_and_new_formats(self):
        expected = datetime.datetime(2026, 10, 1, 6, 59, 17, tzinfo=datetime.timezone.utc).timestamp()
        self.assertEqual(int(parse_wb_date('2026-10-01T06:59:17Z').timestamp()), int(expected))
        self.assertEqual(int(parse_wb_date('2026-10-01T06:59:17.383Z').timestamp()), int(expected))
        self.assertEqual(parse_wb_date('2026-10-01T06:59:17.383Z').microsecond, 383000)
        self.assertEqual(int(parse_wb_date('2026-10-01T09:59:17+03:00').timestamp()), int(expected))

    def test_rejects_unknown_format(self):
        with self.assertRaises(ValueError):
            parse_wb_date('01.10.2026 06:59')

    def test_rejects_date_without_timezone(self):
        with self.assertRaises(ValueError):
            parse_wb_date('2026-10-01T06:59:17')


class WildberriesApiDateFormatsTest(unittest.TestCase):

    def test_archive_and_comment_accept_fractional_seconds(self):
        args = SimpleNamespace(shortsleep=0, days=30, apikey='token')
        api = WildberriesApi(args)
        api.session = MagicMock()
        now = datetime.datetime.now(datetime.timezone.utc)
        new_fmt = now.strftime('%Y-%m-%dT%H:%M:%S.') + f'{now.microsecond // 1000:03d}Z'
        old_fmt = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        unanswered = _json_response(200, {'data': {'feedbacks': [_feedback('new-1', created=new_fmt)]}})
        empty = _json_response(200, {'data': {'feedbacks': []}})
        archive = _json_response(200, {'data': {'feedbacks': [_feedback('old-1', created=old_fmt),
                                                              _feedback('old-2', created=new_fmt)]}})
        api.session.request.side_effect = [unanswered, empty, archive, empty]

        comments = list(api.comments())
        self.assertEqual([c.helper_id for c in comments], ['new-1', 'old-1', 'old-2'])
        self.assertTrue(all(c.date == int(now.timestamp()) for c in comments))


@patch('source.api.WildberriesApi.time.sleep')
class WildberriesApiRetryTest(unittest.TestCase):

    def _api(self):
        api = WildberriesApi(SimpleNamespace(shortsleep=0, days=0, apikey='token'))
        api.session = MagicMock()
        return api

    def test_requests_have_timeout(self, sleep):
        api = self._api()
        api.session.request.return_value = _json_response(200, {'data': {'feedbacks': []}})
        list(api.comments())
        self.assertEqual(api.session.request.call_args.kwargs['timeout'], WB_HTTP_TIMEOUT)

    def test_5xx_is_retried(self, sleep):
        api = self._api()
        api.session.request.side_effect = [
            _json_response(502, {'error': 'bad gateway'}),
            _json_response(200, {'data': {'feedbacks': []}}),
        ]
        list(api.comments())
        self.assertEqual(api.session.request.call_count, 2)

    def test_network_error_is_retried(self, sleep):
        api = self._api()
        api.session.request.side_effect = [
            requests.Timeout('read timed out'),
            requests.ConnectionError('reset'),
            _json_response(200, {'data': {'feedbacks': []}}),
        ]
        list(api.comments())
        self.assertEqual(api.session.request.call_count, 3)

    def test_network_error_gives_up_after_attempts(self, sleep):
        api = self._api()
        api.session.request.side_effect = requests.Timeout('read timed out')
        with self.assertRaises(NonRetryableApiError):
            list(api.comments())
        self.assertEqual(api.session.request.call_count, 3)

    def test_no_wait_after_last_429(self, sleep):
        api = self._api()
        api.session.request.return_value = _json_response(429, {}, headers={'X-Ratelimit-Retry': '7'})
        with self.assertRaises(NonRetryableApiError):
            list(api.comments())
        self.assertEqual(api.session.request.call_count, 6)
        waits = [c.args[0] for c in sleep.call_args_list if c.args[0] == 7.0]
        self.assertEqual(len(waits), 5, 'one 429 wait between each of the 6 attempts, none after the last')

    def test_4xx_is_not_retried(self, sleep):
        api = self._api()
        api.session.request.return_value = _json_response(400, {'error': 'text too long'})
        with self.assertRaises(NonRetryableApiError):
            api.answer(SimpleNamespace(helper_id='id-1', answer='text'))
        self.assertEqual(api.session.request.call_count, 1)


@patch('source.Bots.time.sleep')
class BotAnswerRetryTest(unittest.TestCase):

    def _bot(self, api):
        return Bot(api, generator=MagicMock(), accepter=MagicMock(), maxanswers=10, writer=MagicMock())

    def test_non_retryable_error_is_not_retried(self, sleep):
        api = MagicMock()
        api.answer.side_effect = NonRetryableApiError('WB API 400')
        with self.assertRaises(RuntimeError):
            self._bot(api).answer_with_retry(SimpleNamespace(comment='отзыв'), 3)
        self.assertEqual(api.answer.call_count, 1)

    def test_other_errors_are_still_retried(self, sleep):
        api = MagicMock()
        api.answer.side_effect = [Exception('answer was not saved in ozon'), None]
        self.assertTrue(self._bot(api).answer_with_retry(SimpleNamespace(comment='отзыв'), 3))
        self.assertEqual(api.answer.call_count, 2)


if __name__ == '__main__':
    unittest.main()
