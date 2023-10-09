import random
import logging
import time

from source.Pages import Page
from source.Accepter import Accepter
from source.Writers import Writer
from source.Comments import Comment

logger = logging.getLogger(__name__)

class Bot:

    def __init__(self, page: Page, answers: dict, accepter: Accepter, maxanswers: int, writer : Writer):
        self.page       = page
        self.maxanswers = maxanswers
        self.count      = 0
        self.accepter   = accepter
        self.answers    = answers
        self.writer     = writer

    def process(self):
        with self.writer:
            for comment in self.page.comments():
                if not self.accepter.accept(comment):
                    logger.info(f"пропуск комментария: {comment.star} {comment.comment[:30]}")
                    continue # проверить, что он удачно перейдет к следующему комментарию
                comment.answer = self.generate_answer(comment.star, comment.comment)
                self.answer_with_retry(comment, 3)
                # comment.commit()
                logger.info(self.count)
                if self.count >= self.maxanswers:
                    self.commit_db()
                    break
                self.count += 1
            self.count = 0
            logger.info("СТОП")

    def answer_with_retry(self, comment: Comment, n: int):
        for i in range(n):
            try:
                comment.commit()
                self.writer.write(comment)
                return
            except Exception as e:
                logger.debug(type(e))
                logger.error(e)
                logger.info(f'пробую ответить еще раз на отзыв {comment.comment[:30]}')
                time.sleep(1)
        logger.info(f'не удалось ответить на отзыв {comment.comment[:30]}')
        raise Exception('не удалось ответить на отзыв')

    def generate_answer(self, star, comment):
        comment = comment and not comment.isspace()
        prob = 0.3
        answer = random.choice(self.answers['greetings'])
        if star >= 4:
            if random.random() < prob:
                answer += ' ' + random.choice(self.answers[str(star)])
            else:
                if comment:
                    answer += ' ' + random.choice(self.answers['gratitude'])
                else:
                    answer += ' ' + random.choice(self.answers['gratitude no comment'])
            if random.random() < 0.5 and comment:
                answer += ' ' + random.choice(self.answers['main']) + ' ' +  random.choice(self.answers['recommendations'])
        
        elif star == 3:
            if comment:
                answer += ' ' + random.choice(self.answers['3'])
            else:
                answer += ' ' + random.choice(self.answers['3 no comment'])

        elif star < 3:
            if random.random() < prob:
                answer += ' ' + random.choice(self.answers[str(star)])
            else:
                answer += ' ' + random.choice(self.answers['apologies'])
            if comment:
                answer += ' ' + random.choice(self.answers['examination'])
        
        answer += ' ' + random.choice(self.answers['goodbye'])
        return answer
    
    def example_answers(self):
        print(__name__)
        logger.info('example answers')
        for star in range(6):
            print('=' * 10)
            print('оценка ', star)
            for comment in ('', 'не пустой комментарий'):
                print('комментарий: ', comment)
                print('-' * 10)
                for i in range(3):
                    print(i+1, ')', self.generate_answer(star, comment))
                print()