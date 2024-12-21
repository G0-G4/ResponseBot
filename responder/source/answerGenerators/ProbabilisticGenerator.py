import random

from source.Comment import Comment
from source.answerGenerators.AnswerGenerator import AnswerGenerator


class ProbabilisticGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict):
        super().__init__(answers, substitutions)

    def get_answer(self, comment: Comment):
        star = comment.star
        comment = comment.comment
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
                answer += ' ' + random.choice(self.answers['main']) + ' ' + random.choice(
                    self.answers['recommendations'])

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
