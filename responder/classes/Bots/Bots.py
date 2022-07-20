from ..Pages.Pages import Page, WbPage
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import random
import sys

class Bot:

    def __init__(self, page: Page, answer_file):
        self.time_format = "%d-%m-%Y_%H-%M"
        self.comment_file = time.strftime(self.time_format) + '.txt'
        self.page = page
        self.longsleep = 5
        print(self.comment_file)
        with open (answer_file, 'r', encoding='utf-8') as f:
            self.answers = json.load(f)

    def authorize(self, cookies_path):
        self.page.authorize(cookies_path)
        self.implicitly_wait(30)
    
    def process_page():
        ...

    def process(self):
        ...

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

    def stop_on_event(self, event):
        if event.is_set():
            sys.exit()

    def save_comment(self, star, article, comment, answer):
        with open(self.comment_file, 'a', encoding="utf-8") as f:
            f.write(f'{star} {article}\n' + comment + '\n' + answer + '\n\n')


class WbBot(Bot):
    
    def __init__(self, page: WbPage, answer_file):
        super().__init__(page, answer_file)
    
    def process_page(self, event):
        time.sleep(self.longsleep)
        self.stop_on_event(event)
        stars = self.page.get_stars()
        fields = self.page.get_input_fields()
        open_buttons = self.page.get_open_buttons()
        submit_buttons = self.page.get_submit_buttons()
        articles = self.page.get_articles()
        comments = self.page.get_comments()
        print(articles)
        assert(len(stars) == len(fields) == len(open_buttons) == len(comments))
        for star, field, button, comment, submit, article in zip(
            stars, fields, open_buttons, comments, submit_buttons, articles):
            self.page.wait.until(EC.element_to_be_clickable(button)).click()
            self.stop_on_event(event)
            self.page.wait.until(EC.element_to_be_clickable(field)).clear()
            if event.is_set():
                print('STOPPED')
                sys.exit()
            answer = self.generate_answer(star)
            self.page.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
            time.sleep(0.5)
            self.page.wait.until(EC.element_to_be_clickable(submit)).click()
            if star <= 3:
                self.save_comment(star, article, comment, answer)
            self.stop_on_event(event)

    def process(self, window, event, key):
        
        time.sleep(self.longsleep)
        not_answered_num = self.page.get_not_answered_number()
        while not_answered_num != 0:
            self.process_page(event)
            window.write_event_value(key, '')
            self.page.refresh()
            time.sleep(self.longsleep)
            not_answered_num = self.page.get_not_answered_number()

        print("STOP")