from .Pages import Page, OzPage
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import random
import csv
import sqlite3
from os.path import exists

class Bot:

    def __init__(self, page: Page, answer_file,  maxanswers=float("inf"), db=None):
        self.time_format = "%W-%Y"
        self.comment_file = time.strftime(self.time_format) + '.csv'
        self.page = page
        self.maxanswers = maxanswers
        self.count = 0
        self.open_db(db)
        print(self.comment_file)
        with open (answer_file, 'r', encoding='utf-8') as f:
            self.answers = json.load(f)
        if not exists(self.comment_file):
            self.write_headers()

    def authorize(self, cookies_path):
        self.page.authorize(cookies_path)
        self.page.wait_load()

    def open_db(self, db):
        self.con = sqlite3.connect(db)
        self.cur = self.con.cursor()
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                article  TEXT,
                star     INT,
                date     INT,
                name     TEXT, 
                comment  TEXT, 
                answer   TEXT,
                shop     TEXT
            )""")
    
    # def process(self):
        
    #     time.sleep(self.longsleep)
    #     not_answered_num = self.page.get_not_answered_number()
    #     run = True
    #     while not_answered_num != 0 and run:
    #         run = self.process_page()
    #         self.page.refresh()
    #         self.page.wait_load()
    #         time.sleep(self.longsleep)
    #         not_answered_num = self.page.get_not_answered_number()

    #     print("STOP")
    #     return False

    def process(self):
        for comment in self.page.comments():
            answer = self.generate_answer(comment.star)
            comment.set_answer(answer)
            comment.commit()
            self.write_db(comment)
            # if comment.star < 3:
            #     self.save_comment(comment)
            self.count += 1
            print(self.count)
            if self.count >= self.maxanswers:
                break
        self.commit_db()
        self.count = 0
        print("STOP")

    def generate_answer(self, star):
        prob = 0.3
        answer = random.choice(self.answers['greetings'])
        if star >= 4:
            if random.random() < prob:
                answer += ' ' + random.choice(self.answers[str(star)])
            else:
                answer += ' ' + random.choice(self.answers['gratitude'])
            if random.random() < 0.5:
                answer += ' ' + random.choice(self.answers['main']) + ' ' +  random.choice(self.answers['recommendations'])
        
        elif star == 3:
            answer += ' ' + random.choice(self.answers['3'])

        elif star < 3:
            if random.random() < prob:
                answer += ' ' + random.choice(self.answers[str(star)])
            else:
                answer += ' ' + random.choice(self.answers['apologies'])
        
        answer += ' ' + random.choice(self.answers['goodbye'])
        return answer

    def implicitly_wait(self, seconds):
        self.page.implicitly_wait(seconds)

    def save_comment(self, comment):
        with open(self.comment_file, 'a', encoding = 'utf-8', newline = '') as f:
            writer = csv.writer(f, dialect='excel')
            writer.writerow([comment.article, comment.star, comment.comment, comment.answer])

    def write_headers(self):
        with open(self.comment_file, 'w', encoding = 'utf-8', newline = '') as f:
            writer = csv.writer(f, dialect='excel')
            writer.writerow(['article', 'star', 'comment', 'answer'])

    def write_db(self, comment):
        self.cur.execute("""
            INSERT into comments VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (comment.article, comment.star, comment.date,
        comment.name, comment.comment, comment.answer, comment.shop))

    def commit_db(self):
        self.con.commit()
    
    def __del__(self):
        self.commit_db()


# class WbBot(Bot):
        
#     def process_page(self):

#         for comment in self.page.comments():
#             print(comment)
            
        # time.sleep(self.longsleep)
        # stars = self.page.get_stars()
        # fields = self.page.get_input_fields()
        # open_buttons = self.page.get_open_buttons()
        # submit_buttons = self.page.get_submit_buttons()
        # articles = self.page.get_articles()
        # comments = self.page.get_comments()
        # print(articles)
        # assert(len(stars) == len(fields) == len(open_buttons) == len(comments))
        # for star, field, button, comment, submit, article in zip(
        #     stars, fields, open_buttons, comments, submit_buttons, articles):
        #     self.page.wait.until(EC.element_to_be_clickable(button)).click()
        #     self.page.wait.until(EC.element_to_be_clickable(field)).clear()
        #     answer = self.generate_answer(star)
        #     self.page.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
        #     time.sleep(self.shortsleep)
        #     self.page.wait.until(EC.element_to_be_clickable(submit)).click()
        #     if star <= 3:
        #         self.save_comment(star, article, comment, answer)
        # return True

# class OzBot(Bot):
    
#     def __init__(self, page: OzPage, answer_file, longsleep, shortsleep, max_answers=100):
#         self.max_answers = max_answers
#         self.answers_count = 0
#         super().__init__(page, answer_file, longsleep, shortsleep)
    
#     def type(self, text, elt):
#         for letter in text:
#             elt.send_keys(letter)
#             time.sleep(0.05)

#     def process_page(self):
#         print(self.answers_count)
#         time.sleep(self.longsleep)
#         stars = self.page.get_stars()
#         open_buttons = self.page.get_open_buttons()
#         articles = self.page.get_articles()
#         comments = self.page.get_comments()
#         print(articles)
#         for star, button, comment, article in zip(
#             stars, open_buttons, comments, articles):
#             self.page.wait.until(EC.element_to_be_clickable(button)).click()
#             time.sleep(self.shortsleep)
#             field = self.page.get_input_field()
#             self.page.wait.until(EC.element_to_be_clickable(field)).clear()
#             answer = self.generate_answer(star)
#             self.page.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
#             time.sleep(self.shortsleep)
#             submit = self.page.get_submit_button()
#             self.page.wait.until(EC.element_to_be_clickable(submit)).click()
#             time.sleep(self.shortsleep)
#             self.page.close_input()
#             if star <= 3:
#                 self.save_comment(star, article, comment, answer)
#             self.answers_count += 1
#             if self.answers_count >= self.max_answers:
#                 self.answers_count = 0
#                 return False
#         return True
