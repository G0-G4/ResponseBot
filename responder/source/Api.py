from typing import Generator

from source.Comment import Comment


class Api:

    def comments(self) -> Generator[Comment, None, None]:
        ...

    def answer(self, comment: Comment):
        ...
