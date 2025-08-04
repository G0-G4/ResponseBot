import datetime
import logging
import time
from urllib import response

from playwright.sync_api import sync_playwright
from typing import Generator

import browser_cookie3
import requests

from source.Api import Api
from source.Comment import Comment

logger = logging.getLogger('source')


class OzonApi(Api):

    def __init__(self, args) -> None:
        self.cookies = args.cookies
        self.sleep = args.shortsleep
        self.session = requests.Session()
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
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'x-o3-app-name': 'seller-ui',
            'x-o3-company-id': self.company_id,
            'x-o3-language': 'ru',
            'x-o3-page-type': 'review',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.console = []

    def __enter__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            channel='chrome',
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
            ]
        )
        self.context = self.browser.new_context()
        converter = {
            "sameSite": lambda v: 'Strict' if v.lower().strip() == 'strict' else 'Lax' if v.lower().strip() == 'lax' else 'None',
            "partitionKey": lambda x: ""
        }
        cookies = [{k:  converter.get(k, lambda x: x)(v) for k, v in cookie.items()} for cookie in self.cookies]
        self.context.add_cookies(cookies)
        self.page = self.context.new_page()
        def on_console(msg):
            logger.info(f"browser console {msg.text}")
        self.page.on('console', on_console)
        self.page.goto("https://seller.ozon.ru/app/reviews")
        time.sleep(4)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def __load_cookies(self, args):
        if not args.cookies:
            self.cookies = browser_cookie3.chrome(domain_name='.ozon.ru')
            self.session.cookies = self.cookies
        else:
            for cookie in args.cookies:
                self.session.cookies.set(cookie['name'], cookie['value'])

    def comments(self) -> Generator[Comment, None, None]:
        params = self.load_more_params.copy()
        with self:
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
        resp = self._make_request_via_browser(url, self.headers, payload)
        return resp.get("author", {}).get("name", None)

    def __get_feedbacks(self, params):
        return self._make_request_via_browser(self.url, self.headers, params)

    def _make_request_via_browser(self, url, headers, body):
        request_data = {
            'url': url,
            'headers': headers,
            'body': body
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


    def get_answers(self, uuid):
        payload = {
            'company_id': self.company_id,
            'company_type': 'seller',
            'review_uuid': uuid
        }
        return self._make_request_via_browser(self.comment_answers_url, self.headers, payload)

    def answer(self, comment: Comment):
        payload = {
            'company_id': self.company_id,
            'company_type': 'seller',
            'parent_comment_id': 0,
            'review_uuid': comment.helper_id,
            'text': comment.answer
        }
        self._make_request_via_browser(
            self.answer_url, self.headers, payload)
        time.sleep(self.sleep)
        commited_answers = self.get_answers(comment.helper_id)
        if len(commited_answers['result']) == 0:
            raise Exception('answer was not saved in ozon')
