import logging
from datetime import datetime

logger = logging.getLogger('source')


class Comment():
    def __init__(self, article, star, comment, answer, date, name, shop, client_name, status, helper_id):
        self.article = article
        self.star = star
        self.comment = comment
        self.answer = answer
        self.date = date
        self.name = name
        self.shop = shop
        self.client_name = client_name
        self.status = status
        self.helper_id = helper_id

    def __str__(self):
        return f'\
            article = {self.article}\n\
            star = {self.star}\n\
            comment = {self.comment}\n\
            answer = {self.answer}\n\
            date = {datetime.fromtimestamp(self.date)}\n\
            name = {self.name}\n\
            shop = {self.shop},\n\
            client_name = {self.client_name}\n\
            status = {self.status}'
