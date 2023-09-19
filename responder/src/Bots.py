import json
import random
import sqlite3
import logging

from .Pages import Page


class Bot:

    def __init__(self, page: Page, answer_file,  maxanswers=float("inf"), db=None):
        self.page       = page
        self.maxanswers = maxanswers
        self.count      = 0
        with open (answer_file, 'r', encoding='utf-8') as f:
            self.answers = json.load(f)
        self.__open_db(db)

    def authorize(self, cookies_path):
        self.page.authorize(cookies_path)
        self.page.wait_load()

    def __open_db(self, db):
        self.con = sqlite3.connect(db)
        self.cur = self.con.cursor()
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                ID       INTEGER PRIMARY KEY AUTOINCREMENT,
                article  TEXT,
                star     INT,
                date     INT,
                name     TEXT, 
                comment  TEXT, 
                answer   TEXT,
                shop     TEXT
            )""")

    def process(self):
        i = 0
        for comment in self.page.comments():
            comment.answer = self.generate_answer(comment.star, comment.comment)
            comment.commit()
            self.__write_db(comment)
            self.count += 1
            logging.info(self.count)
            if self.count % 10 == 0:
                self.commit_db()
            if self.count >= self.maxanswers:
                self.commit_db()
                break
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
                    answer += ' ' + random.choice(self.answers['gratitude no commnet'])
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

    def __write_db(self, comment):
        self.cur.execute("INSERT into comments(article, star, date, name, comment, answer, shop) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (comment.article, comment.star, comment.date,
        comment.name, comment.comment, comment.answer, comment.shop))

    def commit_db(self):
        self.con.commit()
        
    def __del__(self):
        self.commit_db()