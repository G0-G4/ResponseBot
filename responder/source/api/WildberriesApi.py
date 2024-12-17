import datetime
import json
import logging
import time
from typing import Generator

import requests

from source.Api import Api
from source.Comment import Comment

logger = logging.getLogger('source')


class WildberriesApi(Api):

    def __init__(self, args):
        self.base = 'https://feedbacks-api.wb.ru'
        # base = 'https://feedbacks-api-sandbox.wb.ru'
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.end_time = time.time() - args.days * 24 * 60 * 60
        self.days = args.days
        self.answer_url = self.base + '/api/v1/feedbacks/answer'
        self.apikey = args.apikey
        self.headers = {
            'Authorization': args.apikey,
            'Content-Type': 'application/json'
        }

    def comments(self) -> Generator[Comment, None, None]:
        for comment in self.iterate_archive():
            yield comment
            time.sleep(self.sleep)
        for comment in self.iterate_comments():
            yield comment
            time.sleep(self.sleep)

    def iterate_archive(self) -> Generator[Comment, None, None]:
        skip = 0
        take = 100
        url = self.base + '/api/v1/feedbacks/archive?order=dateDesc'
        run = True
        while run:
            feedbacks = self.session.get(url + '&skip=' + str(skip) + '&take=' + str(take), headers=self.headers)
            logger.info(feedbacks)
            logger.debug(feedbacks.json())
            if len(feedbacks.json()['data']['feedbacks']) == 0:
                break
            for feedback in feedbacks.json()['data']['feedbacks']:
                date = int(datetime.datetime.strptime(
                    feedback['createdDate'], "%Y-%m-%dT%H:%M:%S%z").timestamp())
                if date < self.end_time:
                    logger.info(
                        'feedback older then ' + str(self.days) + ' days. created at ' + feedback['createdDate'])
                    run = False
                    break
                comment = self.__feedback_to_comment(feedback)
                if feedback['answer'] is not None:
                    comment.answer = feedback['answer']['text']
                    logger.info('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment
            skip += take

    def iterate_comments(self) -> Generator[Comment, None, None]:
        take = 100
        url = self.base + '/api/v1/feedbacks?isAnswered=false&order=dateDesc&skip=0&take=' + str(take)
        run = True
        while run:
            feedbacks = self.session.get(url, headers=self.headers)
            logger.info(feedbacks)
            logger.debug(feedbacks.json())
            if len(feedbacks.json()['data']['feedbacks']) == 0:
                break
            for feedback in feedbacks.json()['data']['feedbacks']:
                comment = self.__feedback_to_comment(feedback)
                if feedback['answer'] is not None:
                    comment.answer = feedback['answer'][
                        'text']
                    logger.info('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment

    def __feedback_to_comment(self, feedback: dict) -> Comment:
        return Comment(
            article=feedback['productDetails']['supplierArticle'],
            star=feedback['productValuation'],
            comment=feedback['text'],
            answer=None,
            date=int(datetime.datetime.strptime(
                feedback['createdDate'], "%Y-%m-%dT%H:%M:%S%z").timestamp()),
            name=feedback['productDetails']['productName'],
            shop='wildberries',
            client_name=feedback['userName'],
            status='normal',
            helper_id=feedback['id']
        )

    def answer(self, comment: Comment):
        payload = json.dumps({
            'id': comment.helper_id,
            'text': comment.answer
        })
        response = self.session.patch(self.answer_url, data=payload, headers=self.headers)
        if response.status_code >= 300:
            raise Exception(response.text)
