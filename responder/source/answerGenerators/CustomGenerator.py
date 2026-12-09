from source.Comment import Comment
from source.answerGenerators import AnswerGenerator


class CustomGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict, custom_generator):
        super().__init__(answers, substitutions)
        self.custom_generator = custom_generator

    def get_answer(self, comment: Comment):
        return self.custom_generator.get_answer(comment)
