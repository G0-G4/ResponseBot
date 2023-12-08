import datetime
import json
import logging
import time

from source.api.ShopApi import ShopApi
from source.Comments import Comment

logger = logging.getLogger('source')


class WildberriesApi(ShopApi):

    def __init__(self, cookies, sleep, days=5):
        super().__init__(cookies, sleep)
        self.end_time = time.time() - days * 24 * 60 * 60
        self.days = days
        self.get_answers_url = 'https://seller-services.wildberries.ru/ns/proxy/feedbacks-questions-suppliers-proxy/api/v1/feedbacks?isAnswered=false&metaDataKeyMustNot=norating&order=dateDesc&skip=0&take=100'
        self.get_archive_url = 'https://seller-services.wildberries.ru/ns/proxy/feedbacks-questions-suppliers-proxy/api/v1/feedbacks?isAnswered=true&metaDataKeyMustNot=norating&nmId=&order=dateDesc&skip=0&take=100'
        self.answer_url = 'https://seller-services.wildberries.ru/ns/proxy/feedbacks-questions-suppliers-proxy/api/v1/feedbacks'

    def comments(self) -> Comment:
        for url in [self.get_answers_url, self.get_archive_url]:
            for comment in self.iterate_comments(url):
                yield comment
                time.sleep(self.sleep)

    def iterate_comments(self, url) -> Comment:
        feedbacks = self.session.get(url).json()
        logger.debug(feedbacks)
        logger.debug(len(feedbacks['data']))
        prev = set()
        curr = set([0])
        while len(feedbacks['data']['feedbacks']) > 0 and prev != curr:
            prev = curr
            curr = set()
            for feedback in feedbacks['data']['feedbacks']:
                if feedback['answer'] != None:
                    continue
                logger.info('wb article ' +
                            str(feedback['productDetails']['nmId']))
                yield Comment(
                    article=feedback['productDetails']['supplierArticle'],
                    star=feedback['productValuation'],
                    comment=feedback['text'],
                    answer=None,
                    date=int(datetime.datetime.strptime(
                        feedback['createdDate'], "%Y-%m-%dT%H:%M:%S%z").timestamp()),
                    name=feedback['productDetails']['productName'],
                    shop='wildberries',
                    answer_func=self.__answer,
                    **{'id': feedback['id']}
                )
                curr.add(feedback['id'])
            feedbacks = self.session.get(url).json()
            logger.debug('loading more')
            logger.debug(feedbacks)
            logger.debug(len(feedbacks['data']))

    def __answer(self, answer, demo, id):
        payload = json.dumps({
            'id': id,
            'text': answer
        })
        if demo:
            return
        response = self.session.patch(self.answer_url, data=payload).json()
        logger.info(response)
        if response['error'] == True:
            raise Exception(response['errorText'])
