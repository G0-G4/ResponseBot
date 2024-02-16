import random
import spintax
import logging

from source.NameParser import NameParser
from source.Comments import Comment

logger = logging.getLogger('source')

NAME = '$name$'
BRAND = '$brand$'

class AnswerGenerator:

    def __init__(self, answers: dict, substitutions: dict):
        self.answers = answers
        self.name_parser = NameParser()
        self.substitutions = substitutions

    def generate_answer(self, star, comment: Comment) -> str:
        ...

    def substitute(self, name, answer):
        if self.substitutions[BRAND]:
            answer = answer.replace(BRAND, self.substitutions[BRAND])
        if name:
            answer = answer.replace(NAME, name)
        return spintax.spin(answer)
    
    def check_answer(self, answer):
        if NAME in answer or BRAND in answer:
            raise RuntimeError('в ответе осталось $name$ или $brand$: "' + answer + '"')
        return answer

class ProbabilisticGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict):
        super().__init__(answers, substitutions)

    def generate_answer(self, star, comment: Comment) -> str:
        name = self.name_parser.get_name(comment.client_name)
        comment = comment.comment
        answer = self.__random_template(star, comment)
        while not name and NAME in answer:
            logger.warning('regenerating answer because name was not found and $name$ remained in answer')
            answer = self.__random_template(star, comment)
        return self.check_answer(self.substitute(name, answer))
    
    def __random_template(self, star, comment: str):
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
    
class ListGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict):
        super().__init__(answers, substitutions)
        self.templates = self.answers['answers']
        self.answers = list(filter(lambda answer: NAME not in answer, self.answers['answers']))

    def generate_answer(self, star, comment: Comment) -> str:
        name = self.name_parser.get_name(comment.client_name)
        if name:
            return self.check_answer(self.substitute(name, random.choice(self.templates)))
        return self.check_answer(self.substitute(name, random.choice(self.answers)))
