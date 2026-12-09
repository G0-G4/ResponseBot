import logging

import spintax

from source.answerGenerators.Constants import *
from source.Comment import Comment
from source.NameParser import NameParser

logger = logging.getLogger('source')


class AnswerGenerator:

    def __init__(self, answers: dict, substitutions: dict):
        self.answers = answers
        self.name_parser = NameParser()
        self.substitutions = substitutions

    def generate_answer(self, comment: Comment) -> str:
        name = self.name_parser.get_name(comment.client_name)
        answer = self.get_answer(comment)
        while not name and NAME in answer:
            logger.warning('regenerating answer because name was not found and $name$ remained in answer')
            answer = self.get_answer(comment)
        return self.check_answer(self.substitute(name, answer))

    def substitute(self, name, answer):
        if BRAND in self.substitutions and self.substitutions[BRAND]:
            answer = answer.replace(BRAND, self.substitutions[BRAND])
        if name:
            answer = answer.replace(NAME, name)
        return spintax.spin(answer)

    def check_answer(self, answer):
        if NAME in answer or BRAND in answer:
            raise RuntimeError('в ответе осталось $name$ или $brand$: "' + answer + '"')
        return answer

    def get_answer(self, comment: Comment):
        ...
