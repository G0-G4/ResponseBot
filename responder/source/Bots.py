import random
import logging
import time

from source.Accepter import Accepter
from source.Writers import Writer
from source.Comments import Comment
from source.CommentsIterator import CommentsIterator
from source.AnswerGenerator import AnswerGenerator

logger = logging.getLogger('source')

class Bot:

    def __init__(self, iterator: CommentsIterator, generator: AnswerGenerator, accepter: Accepter, maxanswers: int, writer : Writer, demo: bool = True):
        self.iterator   = iterator
        self.maxanswers = maxanswers
        self.count      = 0
        self.accepter   = accepter
        self.generator  = generator
        self.writer     = writer
        self.demo       = demo

    def process(self):
        with self.writer:
            for comment in self.iterator.comments():
                if not self.accepter.accept(comment):
                    logger.info(f"пропуск комментария: {comment.star} {comment.comment[:30]}")
                    continue # проверить, что он удачно перейдет к следующему комментарию
                comment.answer = self.generator.generate_answer(comment.star, comment.comment)
                self.answer_with_retry(comment, 3)
                logger.info(self.count)
                if self.count >= self.maxanswers:
                    break
                self.count += 1
            self.count = 0
            logger.info("СТОП")

    def answer_with_retry(self, comment: Comment, n: int):
        for i in range(n):
            try:
                comment.commit(self.demo)
                self.writer.write(comment)
                return
            except Exception as e:
                logger.debug(type(e))
                logger.error(e)
                logger.info(f'пробую ответить еще раз на отзыв {comment.comment[:30]}')
                time.sleep(1)
        logger.info(f'не удалось ответить на отзыв {comment.comment[:30]}')
        raise Exception('не удалось ответить на отзыв')
    
    def example_answers(self):
        logger.info('example answers')
        for star in range(6):
            print('=' * 10)
            print('оценка ', star)
            for comment in ('', 'не пустой комментарий'):
                print('комментарий: ', comment)
                print('-' * 10)
                for i in range(3):
                    print(i+1, ')', self.generator.generate_answer(star, comment))
                print()