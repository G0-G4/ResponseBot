import datetime
import json
import time
import logging
import requests
import browser_cookie3

from source.Comments import Comment
from source.CommentsIterator import CommentsIterator

logger = logging.getLogger('source')


class OzonApi (CommentsIterator):

    def __init__(self, args) -> None:
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.__load_cookies(args)
        self.url = 'https://seller.ozon.ru/api/v3/review/list'
        self.answer_url = 'https://seller.ozon.ru/api/review/comment/create'
        self.comment_answers_url = 'https://seller.ozon.ru/api/review/comment/list'
        self.company_id = args.companyid
        self.load_more_params = {
            'with_counters': False,
            'sort': {'sort_by': 'PUBLISHED_AT', 'sort_direction': 'DESC'},
            'company_type': 'seller',
            'filter': {'interaction_status': ['NOT_VIEWED', 'VIEWED']}, 
            'company_id': self.company_id,
            'pagination_last_timestamp': None,
            'pagination_last_uuid': None}
        self.headers = {
            'authority': 'seller.ozon.ru',
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'ru',
            'content-type': 'application/json',
            'origin': 'https://seller.ozon.ru',
            'referer': 'https://seller.ozon.ru/app/reviews',
            'sec-ch-ua': '"Google Chrome";v="119", "Chromium";v="119", "Not?A_Brand";v="24"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'x-o3-app-name': 'seller-ui',
            'x-o3-company-id': self.company_id,
            'x-o3-language': 'ru',
            'x-o3-page-type': 'review'
        }

    def __load_cookies(self, args):
        if not args.cookies:
            self.cookies = browser_cookie3.chrome(domain_name='.ozon.ru')
            self.session.cookies = self.cookies
        else:
            for cookie in args.cookies:
                self.session.cookies.set(cookie['name'], cookie['value'])

    def comments(self) -> Comment:
        params = self.load_more_params.copy()
        for comment in self.iterate_comments(params):
            yield comment
            time.sleep(self.sleep)

    def iterate_comments(self, params):
        hasnext = True
        feedbacks = self.session.post(self.url, data=json.dumps(
            params), headers=self.headers)
        logger.info(feedbacks)
        feedbacks = feedbacks.json()
        logger.debug(str(feedbacks))
        while hasnext:
            for feedback in feedbacks['result']:
                yield Comment(
                    article=feedback['product']['offer_id'],
                    star=feedback['rating'],
                    comment= feedback['text']['positive'] +
                    ' ' + feedback['text']['negative'] +
                    ' ' + feedback['text']['comment'],
                    answer=None,
                    date=int(datetime.datetime.strptime(
                        feedback['published_at'], '%Y-%m-%dT%H:%M:%S.%f%z').timestamp()),
                    name=feedback['product']['title'],
                    shop='ozon',
                    client_name=feedback['author_name'],
                    status = 'canceled' if feedback['orderDeliveryType'] == 'REVIEW_ORDER_DELIVERY_CANCELED' else 'normal',
                    answer_func=self.__answer,
                    **{'uuid': feedback['uuid']}
                )
                logger.debug(str(feedback))
            params['pagination_last_timestamp'] = feedbacks['pagination_last_timestamp']
            params['pagination_last_uuid'] = feedbacks['pagination_last_uuid']
            hasnext = feedbacks['hasNext']
            feedbacks = self.session.post(self.url, data=json.dumps(
                params), headers=self.headers).json()
            logger.debug(str(feedbacks))

    def get_answers(self, uuid):
        payload = json.dumps({
            'company_id': self.company_id,
            'company_type': 'seller',
            'review_uuid': uuid
        })
        res = self.session.post(self.comment_answers_url,
                                data=payload, headers=self.headers)
        logger.info(res.text)
        return res.json()

    def __answer(self, answer, uuid):
        payload = json.dumps({
            'company_id': self.company_id,
            'company_type': 'seller',
            'parent_comment_id': 0,
            'review_uuid': uuid,
            'text': answer
        })
        response = self.session.post(
            self.answer_url, data=payload, headers=self.headers).text
        commited_answers = self.get_answers(uuid)
        if len(commited_answers['result']) == 0:
            logger.info('ответ не был сохранен')
            raise Exception('answer was not saved in ozon')
