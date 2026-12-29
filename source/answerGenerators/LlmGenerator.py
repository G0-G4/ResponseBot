from langchain_community.chat_models.gigachat import GigaChat
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from source.Comment import Comment
from source.answerGenerators import AnswerGenerator
from source.certs import bundled_ca_bundle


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
            credentials=answers["credentials"],
            model=answers.get("model", "GigaChat-2"),
            verify_ssl_certs=True,
            ca_bundle_file=answers.get("ca_bundle_file") or bundled_ca_bundle(),
        )
        self.chain = chat_template | chat | parser

    def get_answer(self, comment: Comment):
        user_input = f'star = {comment.star}\ncomment = {comment.comment}\nname = {comment.name}\nclient_name = {comment.client_name}'
        return self.chain.invoke({"user_input": user_input})
