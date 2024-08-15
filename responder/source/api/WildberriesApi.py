import datetime
import json
import logging
import time
import requests

from source.Comments import Comment
from source.CommentsIterator import CommentsIterator

logger = logging.getLogger('source')


class WildberriesApi(CommentsIterator):

    def __init__(self, args, days=2):
        self.base = 'https://feedbacks-api.wb.ru'
        # base = 'https://feedbacks-api-sandbox.wb.ru'
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.end_time = time.time() - days * 24 * 60 * 60
        self.days = days
        self.answer_url = self.base + '/api/v1/feedbacks'
        self.apikey = args.apikey
        self.headers = {
            'Authorization': args.apikey
        }

    def comments(self) -> Comment:
        for comment in self.iterate_archive():
            yield comment
            time.sleep(self.sleep)
        for comment in self.iterate_comments():
            yield comment
            time.sleep(self.sleep)

    def iterate_archive(self) -> Comment:
        skip = 0
        take = 100
        url = self.base + '/api/v1/feedbacks/archive?order=dateDesc'
        run = True
        while run:
            feedbacks = self.session.get(url+'&skip='+str(skip)+'&take='+str(take), headers=self.headers)
            logger.info(feedbacks)
            logger.debug(feedbacks.json())
            if len(feedbacks.json()['data']['feedbacks']) == 0:
                run = False
                break
            for feedback in feedbacks.json()['data']['feedbacks']:
                date=int(datetime.datetime.strptime(
                        feedback['createdDate'], "%Y-%m-%dT%H:%M:%S%z").timestamp())
                if date < self.end_time:
                    logger.info('feedback older then ' + str(self.days) + ' days. created at ' + feedback['createdDate'])
                    run = False
                    break
                comment = self.__feedback_to_comment(feedback) 
                if feedback['answer'] != None:
                    comment.answer = feedback['answer']['text'] # TODO remove answer from comment and remove answer function from it
                    logger.info('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment
            skip += take
   
    def iterate_comments(self) -> Comment:
        take=100
        url = self.base + '/api/v1/feedbacks?isAnswered=false&order=dateDesc&skip=0&take=' + str(take)
        run = True
        while run:
            feedbacks = self.session.get(url, headers=self.headers)
            logger.info(feedbacks)
            logger.debug(feedbacks.json())
            if len(feedbacks.json()['data']['feedbacks']) == 0:
                run = False
                break
            for feedback in feedbacks.json()['data']['feedbacks']:
                comment = self.__feedback_to_comment(feedback) 
                if feedback['answer'] != None:
                    comment.answer = feedback['answer']['text'] # TODO remove answer from comment and remove answer function from it
                    logger.info('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment 

    def __feedback_to_comment(self, feedback:dict) -> Comment:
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
            status = 'normal',
            answer_func=self.__answer,
            **{'id': feedback['id']}
        )

    def __answer(self, answer, id):
        payload = json.dumps({
            'id': id,
            'text': answer
        })
        response = self.session.patch(self.answer_url, data=payload, headers=self.headers)
        if response.status_code != 200:
            raise Exception(response.text)
