import datetime
import json
import logging
import time
import requests

from source.Comments import Comment
from source.CommentsIterator import CommentsIterator

logger = logging.getLogger('source')


class WildberriesApi(CommentsIterator):

    def __init__(self, args, days=5):
        base = 'https://feedbacks-api.wb.ru'
        # base = 'https://feedbacks-api-sandbox.wb.ru'
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.end_time = time.time() - days * 24 * 60 * 60
        self.days = days
        self.get_answers_url = base + '/api/v1/feedbacks?isAnswered=false&order=dateDesc&skip=0&take=100'
        self.get_archive_url = base + '/api/v1/feedbacks?isAnswered=true&order=dateDesc&skip=0&take=100' # проверить есть ли смысл
        self.answer_url = base + '/api/v1/feedbacks'
        self.apikey = args.apikey
        self.headers = {
            'Authorization': args.apikey
        }

    def comments(self) -> Comment:
        for url in [self.get_answers_url, self.get_archive_url]:
            for comment in self.iterate_comments(url):
                yield comment
                time.sleep(self.sleep)

    def iterate_comments(self, url) -> Comment:
        feedbacks = self.session.get(url, headers=self.headers)
        logger.info(feedbacks)
        logger.info(feedbacks.text)
        feedbacks = feedbacks.json()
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
                    client_name=feedback['userName'],
                    status = 'normal',
                    answer_func=self.__answer,
                    **{'id': feedback['id']}
                )
                curr.add(feedback['id'])
            feedbacks = self.session.get(url, headers=self.headers).json()
            logger.debug('loading more')
            logger.debug(feedbacks)
            logger.debug(len(feedbacks['data']))

    def __answer(self, answer, id):
        payload = json.dumps({
            'id': id,
            'text': answer
        })
        response = self.session.patch(self.answer_url, data=payload, headers=self.headers)
        if response.status_code != 200:
            raise Exception(response.text)
