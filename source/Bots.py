import logging
import time

from source.Accepter import Accepter
from source.Api import Api, NonRetryableApiError
from source.Comment import Comment
from source.Writers import Writer
from source.answerGenerators.AnswerGenerator import AnswerGenerator

logger = logging.getLogger('source')


class Bot:

    def __init__(self, api: Api, generator: AnswerGenerator, accepter: Accepter, maxanswers: int, writer: Writer,
                 demo: bool = True):
        self.api = api
        self.maxanswers = maxanswers
        self.count = 0
        self.accepter = accepter
        self.generator = generator
        self.writer = writer
        self.demo = demo

    def process(self):
        self.count = 0
        with self.writer:
            for comment in self.api.comments():
                if not self.accepter.accept(comment):
                    logger.info('отзыв пропущен:\n' + str(comment))
                    continue
                comment.answer = self.generator.generate_answer(comment)
                logger.info('отзыв:\n' + str(comment))
                if not self.demo:
                    self.answer_with_retry(comment, 3)
                else:
                    logger.info('Пробный запуск. Ответ не отправлен')
                logger.info(self.count)
                self.writer.write(comment)
                if self.count >= self.maxanswers:
                    break
                self.count += 1
            self.count = 0

    def answer_with_retry(self, comment: Comment, n: int):
        for i in range(n):
            try:
                self.api.answer(comment)
                return True
            except NonRetryableApiError as e:
                logger.error(e)
                break
            except Exception as e:
                logger.error(e)
                logger.info(f'пробую ответить еще раз на отзыв {comment.comment[:30]}')
                time.sleep(1)
        logger.info(f'не удалось ответить на отзыв: "{comment.comment[:30]}..."')
        raise RuntimeError('не удалось ответить на отзыв')
