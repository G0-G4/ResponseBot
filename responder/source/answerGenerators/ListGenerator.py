import random

from source.Comment import Comment
from source.answerGenerators import AnswerGenerator


class ListGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict):
        super().__init__(answers, substitutions)

    def get_answer(self, comment: Comment):
        return random.choice(self.answers[comment.status][str(comment.star)])
