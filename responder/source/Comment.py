import logging
from dataclasses import dataclass

logger = logging.getLogger('source')


@dataclass
class Comment:
    article: str | None
    star: int
    comment: str
    answer: str | None
    date: int # TODO output as date
    name: str | None
    shop: str
    client_name: str
    status: str
    helper_id: str
