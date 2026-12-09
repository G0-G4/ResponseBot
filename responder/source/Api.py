from typing import Generator

from source.Comment import Comment


class NonRetryableApiError(Exception):
    """Raised by an Api when repeating the same call cannot help: the request
    was rejected as invalid, or the Api already retried it itself. Bot does
    not retry these."""


class Api:

    def comments(self) -> Generator[Comment, None, None]:
        ...

    def answer(self, comment: Comment):
        ...
