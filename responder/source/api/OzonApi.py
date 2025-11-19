import datetime
import logging
import ssl
import time
from typing import Generator
from urllib import response

import browser_cookie3
import requests
from playwright.sync_api import sync_playwright

from source.Api import Api
from source.Comment import Comment

logger = logging.getLogger('source')


class OzonApi(Api):

    def __init__(self, args) -> None:
        self.args = args
        self.sleep = args.shortsleep
        self.method = args.ozonrequestmethod
        if self.method == 'requests':
            self.session = requests.Session()
        
        # Configure TLS settings similar to browser
            tls_ciphers = [
                'TLS_AES_128_GCM_SHA256',
                'TLS_AES_256_GCM_SHA384',
                'TLS_CHACHA20_POLY1305_SHA256',
                'ECDHE-ECDSA-AES256-GCM-SHA384',
                'ECDHE-RSA-AES256-GCM-SHA384',
                'ECDHE-ECDSA-CHACHA20-POLY1305',
                'ECDHE-RSA-CHACHA20-POLY1305',
                'ECDHE-ECDSA-AES128-GCM-SHA256',
                'ECDHE-RSA-AES128-GCM-SHA256',
                'ECDHE-ECDSA-AES128-SHA256',
                'ECDHE-RSA-AES128-SHA256',
                'ECDHE-ECDSA-AES256-SHA',
                'ECDHE-RSA-AES256-SHA',
                'ECDHE-ECDSA-AES128-SHA',
                'ECDHE-RSA-AES128-SHA',
            ]

            # Create custom SSL context
            ssl_context = ssl.create_default_context()
            ssl_context.options |= ssl.OP_NO_SSLv2
            ssl_context.options |= ssl.OP_NO_SSLv3
            ssl_context.options |= ssl.OP_NO_COMPRESSION
            ssl_context.set_ciphers(':'.join(tls_ciphers))

            # Create adapter with custom SSL context (compatible with older requests versions)
            adapter = requests.adapters.HTTPAdapter(max_retries=3)
            adapter.init_poolmanager(
                connections=requests.adapters.DEFAULT_POOLSIZE,
                maxsize=requests.adapters.DEFAULT_POOLSIZE,
                block=requests.adapters.DEFAULT_POOLBLOCK,
                ssl_context=ssl_context
            )
            self.session.mount('https://', adapter)

        self.__load_cookies(args)
        self.url = 'https://seller.ozon.ru/api/v4/review/list'
        self.answer_url = 'https://seller.ozon.ru/api/review/comment/create'
        self.comment_answers_url = 'https://seller.ozon.ru/api/review/comment/list'
        self.company_id = args.companyid
        self.load_more_params = {
            'sort': {'sort_direction': 'DESC'},
            'company_type': 'seller',
            'filter': {"published_at": {}, 'interaction_status': ['NOT_VIEWED', 'VIEWED']},
            'company_id': self.company_id,
            'last_review': None
        }
        self.headers = {
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'ru',
            'cache-control': 'no-cache',
            'content-type': 'application/json',
            'origin': 'https://seller.ozon.ru',
            'pragma': 'no-cache',
            'priority': 'u=1, i',
            'referer': 'https://seller.ozon.ru/app/reviews',
            'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'x-o3-app-name': 'seller-ui',
            'x-o3-company-id': self.company_id,
            'x-o3-language': 'ru',
            'x-o3-page-type': 'review',
        }

    def __load_cookies(self, args):
        if self.method == 'requests':
            if not args.cookies:
                self.cookies = browser_cookie3.chrome(domain_name='.ozon.ru')
                self.session.cookies = self.cookies
            else:
                for cookie in args.cookies:
                    self.session.cookies.set(cookie['name'], cookie['value'])
        else:
            self.cookies = args.cookies

    def __enter__(self):
        if self.method == 'browser':
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                channel='chrome',
                headless=not self.args.show_browser,
                args=[
                    '--disable-blink-features=AutomationControlled',
                ]
            )
            self.context = self.browser.new_context()
            converter = {
                "sameSite": lambda v: 'Strict' if v.lower().strip() == 'strict' else 'Lax' if v.lower().strip() == 'lax' else 'None',
                "partitionKey": lambda x: ""
            }
            cookies = [{k: converter.get(k, lambda x: x)(v) for k, v in cookie.items()} for cookie in self.cookies]
            self.context.add_cookies(cookies)
            self.page = self.context.new_page()
            def on_console(msg):
                logger.info(f"browser console {msg.text}")
            self.page.on('console', on_console)
            self.page.goto("https://seller.ozon.ru/app/reviews")
            if self.args.browser_wait_seconds > 0:
                time.sleep(self.args.browser_wait_seconds)
            else:
                input("нажмите enter для продолжения >>> ")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.method == 'browser':
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()

    def comments(self) -> Generator[Comment, None, None]:
        params = self.load_more_params.copy()
        if self.method == 'browser':
            with self:
                for comment in self.iterate_comments(params):
                    yield comment
                    time.sleep(self.sleep)
        else:
            for comment in self.iterate_comments(params):
                yield comment
                time.sleep(self.sleep)

    def iterate_comments(self, params):
        hasnext = True
        while hasnext:
            feedbacks = self.__get_feedbacks(params)
            for feedback in feedbacks['result']:
                yield Comment(
                    article=feedback['product']['offer_id'],
                    star=feedback['rating'],
                    comment=feedback['text'],
                    answer=None,
                    date=int(datetime.datetime.strptime(
                        feedback['published_at'], '%Y-%m-%dT%H:%M:%S.%f%z').timestamp()),
                    name=feedback['product']['title'],
                    shop='ozon',
                    client_name=self.get_client_name(feedback['uuid']),
                    status='canceled' if feedback[
                                             'orderDeliveryType'] == 'REVIEW_ORDER_DELIVERY_CANCELED' else 'normal',
                    helper_id=feedback['uuid']
                )
                logger.debug(str(feedback))
            params['last_review'] = feedbacks.get('last_review', None)
            hasnext = feedbacks.get('hasNext', False)

    def get_client_name(self, review_uuid: str):
        url = "https://seller.ozon.ru/api/v2/review/detail"
        payload = {
            "company_id":self.company_id,
            "company_type":"seller",
            "review_uuid": review_uuid
        }
        resp = self._make_request(url, self.headers, payload)
        return resp.get("author", {}).get("name", None)

    def _make_request(self, url, headers, payload):
        if self.method == 'requests':
            response = self.session.post(url, json=payload, headers=headers)
            logger.info(response)
            if response.status_code != 200:
                raise Exception(f"failed to make request get response {response.text}")
            logger.debug(response.text)
            return response.json()
        else:
            request_data = {
                'url': url,
                'headers': headers,
                'body': payload
            }
            time.sleep(self.sleep)
            response = self.page.evaluate("""async (data) => {
                response = await fetch(data.url, {
                    method: 'POST',
                    headers: data.headers,
                    body: JSON.stringify(data.body)
                }).then(response => response).catch((error) => console.error(error));
                if (response.ok) {
                    return response.json()
                }
                console.error(response.text());
                return null;
            }""", request_data)
            logger.info(f"response from js {response}")
            return response

    def __get_feedbacks(self, params):
        return self._make_request(self.url, self.headers, params)

    def get_answers(self, uuid):
        payload = {
            'company_id': self.company_id,
            'company_type': 'seller',
            'review_uuid': uuid
        }
        return self._make_request(self.comment_answers_url, self.headers, payload)

    def answer(self, comment: Comment):
        payload = {
            'company_id': self.company_id,
            'company_type': 'seller',
            'parent_comment_id': 0,
            'review_uuid': comment.helper_id,
            'text': comment.answer
        }
        self._make_request(self.answer_url, self.headers, payload)
        time.sleep(self.sleep)
        commited_answers = self.get_answers(comment.helper_id)
        if len(commited_answers['result']) == 0:
            raise Exception('answer was not saved in ozon')
