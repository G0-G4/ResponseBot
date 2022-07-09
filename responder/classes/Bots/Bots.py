from ..Pages.Pages import Page, WbPage
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import random


class Bot:

    def __init__(self, page: Page, answer_file):
        self.page = page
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
        greeting = random.choice(self.answers['greetings'])
        middle = random.choice(self.answers[str(star)])
        answer = greeting + ' ' + middle
        return answer

    def implicitly_wait(self, seconds):
        self.page.implicitly_wait(seconds)


class WbBot(Bot):
    
    def __init__(self, page: WbPage, answer_file):
        super().__init__(page, answer_file)

    def process_page(self, event):
        time.sleep(5)
        stars = self.page.get_stars()
        fields = self.page.get_input_fields()
        open_buttons = self.page.get_open_buttons()
        submit_buttons = self.page.get_submit_buttons()
        comments = self.page.get_comments()
        assert(len(stars) == len(fields) == len(open_buttons) == len(comments))
        for star, field, button, comment in zip(
            stars, fields, open_buttons, comments):
            self.page.wait.until(EC.element_to_be_clickable(button)).click()
            self.page.wait.until(EC.element_to_be_clickable(field)).clear()
            answer = self.generate_answer(star)
            # time.sleep(0.1)
            self.page.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
            # with open('res.txt', 'a', encoding="utf-8") as f:
            #     f.write(comment + '\n' + answer + '\n')
            if event.is_set():
                return

    def process(self, window, event, key):
        self.process_page(event)
        while button_next := self.page.get_next_button():
            self.page.wait.until(EC.element_to_be_clickable(button_next)).click()
            self.process_page(event)
            window.write_event_value(key, '')
            if event.is_set():
                break
        # print('END!!!')
            