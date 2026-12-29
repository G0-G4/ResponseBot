import datetime
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.append('.')

from source.Comment import Comment
from source.api.OzonApi import OzonApi

_PUBLISHED = '2026-03-01T12:00:00.000000+0300'


def _review(uuid, canceled=False, text='хорошо'):
    return {
        'uuid': uuid,
        'product': {'offer_id': 'sku-' + uuid, 'title': 'Товар'},
        'rating': 5,
        'text': text,
        'published_at': _PUBLISHED,
        'orderDeliveryType': 'REVIEW_ORDER_DELIVERY_CANCELED' if canceled else 'REVIEW_ORDER_DELIVERY_DONE',
    }


class OzonApiTest(unittest.TestCase):

    def setUp(self):
        self.sleep_patch = patch('source.api.OzonApi.time.sleep')
        self.sleep_patch.start()
        self.addCleanup(self.sleep_patch.stop)

    def _api(self, **overrides):
        values = dict(
            shortsleep=0,
            ozonrequestmethod='browser',
            companyid='42',
            cookies=None,
            show_browser=False,
            user_data_dir='./settings/user_data',
            browser_wait_seconds=5,
        )
        values.update(overrides)
        return OzonApi(SimpleNamespace(**values))

    def test_iterate_comments_maps_pages(self):
        api = self._api()
        pages = [
            {
                'result': [_review('u1', canceled=True), _review('u2', text='')],
                'last_review': {'uuid': 'u2'},
                'hasNext': True,
            },
            {
                'result': [_review('u3')],
                'hasNext': False,
            },
        ]
        cursors = []

        def make_request(url, headers, payload):
            if url.endswith('/review/detail'):
                if payload['review_uuid'] == 'u1':
                    return {'author': {'name': 'Ольга'}}
                return {}
            cursors.append(payload.get('last_review'))
            return pages.pop(0)

        api._make_request = make_request
        comments = list(api.iterate_comments(api.load_more_params.copy()))
        expected_date = int(datetime.datetime.strptime(
            _PUBLISHED, '%Y-%m-%dT%H:%M:%S.%f%z').timestamp())

        self.assertEqual(['u1', 'u2', 'u3'], [c.helper_id for c in comments])
        self.assertEqual('canceled', comments[0].status)
        self.assertEqual('normal', comments[1].status)
        self.assertEqual('normal', comments[2].status)
        self.assertEqual('Ольга', comments[0].client_name)
        self.assertIsNone(comments[1].client_name)
        self.assertEqual('', comments[1].comment)
        self.assertEqual('sku-u3', comments[2].article)
        self.assertEqual('Товар', comments[2].name)
        self.assertEqual('ozon', comments[2].shop)
        self.assertEqual(5, comments[2].star)
        self.assertTrue(all(c.date == expected_date for c in comments))
        self.assertEqual([None, {'uuid': 'u2'}], cursors)

    def test_browser_request_evaluates_fetch(self):
        api = self._api()
        api.page = MagicMock()
        api.page.evaluate.return_value = {'result': []}
        headers = {'x-o3-company-id': '42'}
        payload = {'company_id': '42'}
        result = api._make_request('https://seller.ozon.ru/api/v4/review/list', headers, payload)
        self.assertEqual({'result': []}, result)
        script, data = api.page.evaluate.call_args.args
        self.assertIn('fetch', script)
        self.assertEqual({
            'url': 'https://seller.ozon.ru/api/v4/review/list',
            'headers': headers,
            'body': payload,
        }, data)

    def test_browser_context_uses_chrome_profile(self):
        api = self._api(user_data_dir='/tmp/ozon-profile', show_browser=True)
        playwright = MagicMock()
        context = playwright.chromium.launch_persistent_context.return_value
        page = context.new_page.return_value
        with patch('source.api.OzonApi.sync_playwright') as sync_playwright:
            sync_playwright.return_value.start.return_value = playwright
            with api:
                pass
        launch = playwright.chromium.launch_persistent_context.call_args.kwargs
        self.assertEqual('chrome', launch['channel'])
        self.assertEqual('/tmp/ozon-profile', launch['user_data_dir'])
        self.assertFalse(launch['headless'])
        self.assertIn('--disable-blink-features=AutomationControlled', launch['args'])
        page.goto.assert_called_once_with('https://seller.ozon.ru/app/reviews')
        page.close.assert_called_once()
        context.close.assert_called_once()
        playwright.stop.assert_called_once()

    def test_requests_error_raises(self):
        api = self._api()
        api.method = 'requests'
        api.session = MagicMock()
        api.session.post.return_value = MagicMock(status_code=401, text='unauthorized')
        with self.assertRaises(Exception) as ctx:
            api._make_request('https://seller.ozon.ru/api/v4/review/list', {}, {'a': 1})
        self.assertIn('unauthorized', str(ctx.exception))
        self.assertEqual(1, api.session.post.call_count)

    def test_answer_raises_when_ozon_did_not_save_it(self):
        api = self._api()
        api._make_request = lambda url, headers, payload: {'result': []}
        comment = Comment('sku', 5, 'текст', 'спасибо', 0, 'Товар', 'ozon', 'Ольга', 'normal', 'uuid-1')
        with self.assertRaises(Exception) as ctx:
            api.answer(comment)
        self.assertIn('answer was not saved in ozon', str(ctx.exception))

    def test_answer_checks_that_ozon_saved_it(self):
        api = self._api()
        calls = []

        def make_request(url, headers, payload):
            calls.append((url, payload['text'] if 'text' in payload else payload['review_uuid']))
            if url == api.comment_answers_url:
                return {'result': [{'id': 1}]}
            return {}

        api._make_request = make_request
        comment = Comment('sku', 5, 'текст', 'спасибо', 0, 'Товар', 'ozon', 'Ольга', 'normal', 'uuid-1')
        api.answer(comment)
        self.assertEqual([
            (api.answer_url, 'спасибо'),
            (api.comment_answers_url, 'uuid-1'),
        ], calls)


if __name__ == '__main__':
    unittest.main()
