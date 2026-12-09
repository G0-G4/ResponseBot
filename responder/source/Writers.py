import csv
import logging
import sqlite3
from datetime import datetime

from source.Comment import Comment


class Writer:

    def __init__(self, name: str):
        self.name = name

    def write(self, comment: Comment):
        ...

    def __enter__(self):
        ...

    def __exit__(self, exception_type, exception_value, traceback):
        ...


class SqliteWriter(Writer):

    def __open(self, db: str):
        self.counter = 0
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

    def write(self, comment: Comment):
        self.cur.execute(
            "INSERT into comments(article, star, date, name, comment, answer, shop) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (comment.article, comment.star, comment.date,
             comment.name, comment.comment, comment.answer, comment.shop))
        self.counter += 1
        if self.counter % 10 == 0:
            self.con.commit()

    def __enter__(self):
        self.__open(self.name + '.db')

    def __exit__(self, exception_type, exception_value, traceback):
        logging.debug('closing db connection')
        self.con.commit()
        self.con.close()


class CsvWriter(Writer):

    def write(self, comment: Comment):
        comment.comment = comment.comment.replace('\n', ' ')
        comment.answer = comment.answer.replace('\n', ' ')
        self.writer.writerow([
            comment.article,
            comment.star,
            datetime.fromtimestamp(comment.date),
            comment.name,
            comment.comment,
            comment.answer,
            comment.shop])

    def __enter__(self):
        self.file = open(self.name + '.csv', 'a', encoding='utf-8', newline='')
        self.writer = csv.writer(self.file, delimiter='\t')

    def __exit__(self, exception_type, exception_value, traceback):
        self.file.close()
