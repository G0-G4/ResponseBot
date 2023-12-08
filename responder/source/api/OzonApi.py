import datetime
import json
import time
import logging

from source.api.ShopApi import ShopApi
from source.Comments import Comment

logger = logging.getLogger('source')


class OzonApi (ShopApi):

    def __init__(self, cookies, sleep) -> None:
        super().__init__(cookies, sleep)
        self.failes = 0
        self.url = 'https://seller.ozon.ru/api/v3/review/list'
        self.answer_url = 'https://seller.ozon.ru/api/review/comment/create'
        self.comment_answers_url = 'https://seller.ozon.ru/api/review/comment/list'
        self.company_id = '4281'
        self.load_more_params = {
            'with_counters': False,
            'sort': {'sort_by': 'PUBLISHED_AT', 'sort_direction': 'DESC'},
            'company_type': 'seller',
            'filter': {'interaction_status': ['VIEWED']}, #TODO проверить можно ли в списке указать VIEWED и NOT_VIEWED одновременно 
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
            'x-o3-company-id': '4281',
            'x-o3-language': 'ru',
            'x-o3-page-type': 'review'
        }

    def comments(self) -> Comment:
        params = self.load_more_params
        for comment in self.iterate_comments(params):
            yield comment
            time.sleep(self.sleep)
            if self.failes > 3:
                logger.info(
                    'не удалось сохранить больше 3 отзывов. Подождите некоторое время до следующего запуска')
                return

    def iterate_comments(self, params):
        hasnext = True
        feedbacks = self.session.post(self.url, data=json.dumps(
            params), headers=self.headers).json()
        logger.debug(str(feedbacks))
        while hasnext:
            for feedback in feedbacks['result']:
                yield Comment(
                    article=feedback['product']['offer_id'],
                    star=feedback['rating'],
                    comment='Достоинства: ' + feedback['text']['positive'] +
                    ' Недостатки: ' + feedback['text']['negative'] +
                    ' Комментарий: ' + feedback['text']['comment'],
                    answer=None,
                    date=int(datetime.datetime.strptime(
                        feedback['published_at'], '%Y-%m-%dT%H:%M:%S.%f%z').timestamp()),  # convert to timestamp,
                    name=feedback['product']['title'],
                    shop='ozon',
                    answer_func=self.__answer,
                    **{'uuid': feedback['uuid']}
                )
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

    def __answer(self, answer, demo, uuid):
        payload = json.dumps({
            'company_id': self.company_id,
            'company_type': 'seller',
            'parent_comment_id': 0,
            'review_uuid': uuid,
            'text': answer
        })
        if demo:  # TODO перенести в Comment
            return
        response = self.session.post(
            self.answer_url, data=payload, headers=self.headers).text
        commited_answers = self.get_answers(uuid)
        if len(commited_answers['result']) == 0:
            self.failes += 1
            logger.info('ответ не был сохранен')
            raise Exception('answer was not saved in ozon')
