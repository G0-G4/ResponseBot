import logging
import requests
import json
import time

from source.Comments import Comment
from source.CommentsIterator import CommentsIterator

logger = logging.getLogger('source')

def check_auth(func):
    def inner(self, *args, **kwargs): 
        res = func(self, *args, **kwargs)
        if res.status_code == 403:
            logger.info('getting new token')
            self.token = self.get_access_token(self.company_id, self.api_key)
            self.headers['Authorization'] = f'Bearer {self.token}'
            res = func(self, *args, **kwargs)
        return res
    return inner

class AvitoApi(CommentsIterator):

    def __init__(self, args) -> None:
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.auth_url = 'https://api.avito.ru/token/'
        self.url = 'https://api.avito.ru/ratings/v1/reviews?limit=50&offset='
        self.answer_url = 'https://api.avito.ru/ratings/v1/answers'
        self.company_id = args.companyid
        self.api_key = args.apikey
        self.token = self.get_access_token(self.company_id, self.api_key)
        self.headers = {'Authorization': f'Bearer {self.token}', 'Content-type': 'application/json'}

    def get_access_token(self, client_id, secret):
        data = f'grant_type=client_credentials&client_id={client_id}&client_secret={secret}'
        res = self.session.post(self.auth_url, data=data, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        logger.info(res)
        return res.json()['access_token']

    def comments(self) -> Comment:
        offset = 0
        feedbacks = self.get_feedbacks(offset).json()
        hasNext = feedbacks['total'] > 0
        while hasNext:
            for feedback in feedbacks['reviews']:
                logger.debug(str(feedback))
                if 'answer' in feedback or not feedback['canAnswer']:
                    logger.info('skipping because answer is not null or canAnswer is false\n' + str(feedback))
                    continue
                yield Comment(
                        article=feedback['item']['id'],
                        star=feedback['score'],
                        comment=feedback['text'],
                        answer=None,
                        date=feedback['createdAt'],
                        name=feedback['item']['title'],
                        shop='avito',
                        client_name=feedback['sender']['name'],
                        status = 'normal',
                        answer_func=self.__answer,
                        **{'reviewId': feedback['id']}
                    )
                time.sleep(self.sleep)
            offset += len(feedbacks['reviews'])
            feedbacks = self.get_feedbacks(offset).json()
            hasNext = len(feedbacks['reviews']) > 0
                
    @check_auth
    def get_feedbacks(self, offset):
        feedbacks = self.session.get(self.url + str(offset), headers=self.headers)
        logger.info(feedbacks)
        logger.debug(feedbacks.text)
        return feedbacks
            
    @check_auth
    def __answer(self, message, reviewId):
        payload = json.dumps({
            'message': message,
            'reviewId': reviewId
        })
        response = self.session.post(self.answer_url, data=payload, headers=self.headers)
        if response.status_code != 200:
            raise Exception(response.text)
        return response