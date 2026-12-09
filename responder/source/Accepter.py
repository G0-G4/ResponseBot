import logging
import re

from source.Comment import Comment

logger = logging.getLogger('source')


class Accepter:

    def __init__(self, star: int, stop_words: set, skip_canceled: bool = False, skip_normal: bool = False,
                 skip_empty: bool = False, skip_not_empty: bool = False):
        self.star = star
        self.stop_words = stop_words
        self.skip_canceled = skip_canceled
        self.skip_normal = skip_normal
        self.skip_empty = skip_empty
        self.skip_not_empty = skip_not_empty

    def accept(self, comment: Comment) -> bool:
        if self.skip_canceled and comment.status == 'canceled':
            logger.info("пропуск т.к. статус отзыва canceled")
            return False
        if self.skip_normal and comment.status == 'normal':
            logger.info("пропуск т.к. статус отзыва normal")
            return False
        if comment.star < self.star:
            logger.info(f"пропуск т.к. {comment.star} < {self.star}")
            return False
        if self.stop_word_in(comment.comment):
            logger.info("пропуск т.к. отзыв содержит стоп слово")
            return False
        if self.skip_empty and comment.comment.strip() == '':
            logger.info("пропуск т.к. отзыв пустой")
            return False
        if self.skip_not_empty and comment.comment.strip() != '':
            logger.info("пропуск т.к. отзыв не пустой")
            return False
        return True

    def stop_word_in(self, comment: str) -> bool:
        comment = self.remove_punctuation(comment).lower()
        words = set(comment.split())
        return bool(words & self.stop_words)

    def remove_punctuation(self, text):
        return re.sub(r'[^\w\s]|_', '', text)
