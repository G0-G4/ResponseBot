import logging
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger('source')


@dataclass
class Comment:
    article: str | None
    star: int
    comment: str
    answer: str | None
    date: int
    name: str | None
    shop: str
    client_name: str
    status: str
    helper_id: str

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