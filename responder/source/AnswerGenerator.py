import random
import spintax
import logging

from source.NameParser import NameParser
from source.Comments import Comment
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_models.gigachat import GigaChat

logger = logging.getLogger('source')

NAME = '$name$'
BRAND = '$brand$'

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

    def get_answer(self, comment: Comment):
        return random.choice(self.answers[comment.status][str(comment.star)])
    

class LlmGenerator(AnswerGenerator):

    def __init__(self, answers: dict, substitutions: dict):
        super().__init__(answers, substitutions)
        chat_template = ChatPromptTemplate.from_messages(
            [
                ("system", answers["system"]),
                ("human", "{user_input}")
            ]
        )
        parser = StrOutputParser()
        chat = GigaChat(
            credentials=answers["credentials"], verify_ssl_certs=False)
        self.chain = chat_template | chat | parser

    def get_answer(self, comment: Comment):
        user_input = f'star = {comment.star}\ncomment = {comment.comment}\nname = {comment.name}\nclient_name = {comment.client_name}'
        return self.chain.invoke({"user_input": user_input})
