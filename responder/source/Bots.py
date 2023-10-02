import random
import sqlite3
import logging

from source.Pages import Page
from source.Accepter import Accepter
from source.Writers import Writer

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
                    logging.info(f"skipping comment {comment.star} {comment.comment[:30]}")
                    continue # проверить, что он удачно перейдет к следующему комментарию
                comment.answer = self.generate_answer(comment.star, comment.comment)
                comment.commit()
                self.writer.write(comment)
                logging.info(self.count)
                if self.count >= self.maxanswers:
                    self.commit_db()
                    break
                self.count += 1
            self.count = 0
            logging.info("STOP")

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