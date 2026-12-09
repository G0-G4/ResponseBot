import datetime
import json
import logging
import time
from typing import Generator

import requests

from source.Api import Api
from source.Comment import Comment
from source.api.AvitoApi import check_auth

logger = logging.getLogger('source')


class AvitoChat(Api):

    def __init__(self, args) -> None:
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.auth_url = 'https://api.avito.ru/token/'
        self.company_id = args.companyid
        self.api_key = args.apikey
        self.old = args.old * 60 * 60
        self.new = args.new * 60 * 60
        self.token = self.get_access_token(self.company_id, self.api_key)
        self.headers = {'Authorization': f'Bearer {self.token}',
                        'Content-type': 'application/json'}
        self.user_id = self.get_info().json()['id']
        self.url = f'https://api.avito.ru/messenger/v2/accounts/{self.user_id}/chats?offset='
        self.answer_url = f'https://api.avito.ru/messenger/v1/accounts/{self.user_id}/chats/$chat_id$/'

    def get_access_token(self, client_id, secret):
        data = f'grant_type=client_credentials&client_id={client_id}&client_secret={secret}'
        res = self.session.post(self.auth_url, data=data, headers={
            'Content-Type': 'application/x-www-form-urlencoded'})
        logger.info(res)
        return res.json()['access_token']

    def comments(self) -> Generator[Comment, None, None]:
        offset = 0
        chats = self.get_chats(offset).json()
        hasNext = len(chats['chats']) > 0
        while hasNext:
            for chat in chats['chats']:
                logger.debug(str(chat))
                message = chat['last_message']
                logger.info(str(message))
                dt = int(time.time() - message['delivered'])
                if dt >= self.old:
                    logger.info('skipping because to much time has passed ' +
                                str(datetime.timedelta(seconds=dt)))
                    hasNext = False
                    break
                if dt <= self.new:
                    logger.info('skipping because not enough time has passed ' +
                                str(datetime.timedelta(seconds=dt)))
                    continue
                if message['direction'] == 'out':
                    logger.info('skipping because last message is outcoming\n')
                    continue
                if 'read' in message and message['read'] != None:
                    logger.info('skipping because message is already read\n')
                    continue
                if message['type'] == 'system':
                    logger.info('skipping because message is system\n')
                    continue
                if 'text' in message['content'] and message['content']['text'] == 'Сообщение удалено':
                    logger.info('skipping because message is deleted\n')
                    continue
                yield Comment(
                    article=None,
                    star=0,
                    comment=message['content']['text'].strip() if 'text' in message['content'] and message['content'][
                        'text'] else '',
                    answer=None,
                    date=message['delivered'],
                    name=None,
                    shop='avitochat',
                    client_name=chat['users'][0]['name'],
                    status='normal',
                    helper_id=chat['id']
                )
                time.sleep(self.sleep)
            offset += len(chats['chats'])
            chats = self.get_chats(offset).json()
            hasNext = len(chats['chats']) > 0 if hasNext else False

    @check_auth
    def get_chats(self, offset):
        chats = self.session.get(
            self.url + str(offset), headers=self.headers)
        logger.info(chats)
        logger.debug(chats.text)
        return chats

    @check_auth
    def get_info(self):
        info = self.session.get(
            'https://api.avito.ru/core/v1/accounts/self', headers=self.headers)
        logger.info(info)
        logger.debug(info)
        return info

    @check_auth
    def answer(self, comment: Comment):
        chat_id = comment.helper_id
        payload = json.dumps({
            'message': {'text': comment.answer},
            'type': 'text'
        })
        response = self.session.post(self.answer_url.replace(
            '$chat_id$', chat_id) + 'messages', data=payload, headers=self.headers)
        if response.status_code != 200:
            raise Exception(str(response))
        self.__read_chat(chat_id)
        return response

    @check_auth
    def __read_chat(self, chat_id):
        response = self.session.post(self.answer_url.replace(
            '$chat_id$', chat_id) + 'read', headers=self.headers)
        if response.status_code != 200:
            raise Exception(str(response))
        return response
