import sys
import unittest
from unittest.mock import patch

sys.path.append('.')

from source.Comment import Comment
from source.answerGenerators.Constants import BRAND
from source.answerGenerators.ProbabilisticGenerator import ProbabilisticGenerator


def _answers():
    return {
        'greetings': ['здравствуйте'],
        '5': ['отлично'],
        '4': ['хорошо'],
        '3': ['учтем'],
        '3 no comment': ['без текста'],
        '2': ['жаль'],
        '1': ['очень жаль'],
        'gratitude': ['спасибо'],
        'gratitude no comment': ['спасибо за оценку'],
        'main': ['рады'],
        'recommendations': ['возвращайтесь'],
        'apologies': ['извините'],
        'examination': ['разберемся'],
        'goodbye': ['до свидания'],
    }


def _comment(star, text):
    return Comment(None, star, text, None, 0, None, 'wb', '', 'normal', '1')


class ProbabilisticGeneratorTest(unittest.TestCase):

    def _answer(self, comment, rolls):
        generator = ProbabilisticGenerator(_answers(), {})
        with patch('source.answerGenerators.ProbabilisticGenerator.random.random', side_effect=rolls):
            return generator.get_answer(comment)

    def test_high_star_with_text_can_use_star_text_and_recommendation(self):
        self.assertEqual(
            'здравствуйте отлично рады возвращайтесь до свидания',
            self._answer(_comment(5, 'есть текст'), [0.1, 0.1]))

    def test_high_star_with_text_can_thank_without_recommendation(self):
        self.assertEqual(
            'здравствуйте спасибо до свидания',
            self._answer(_comment(5, 'есть текст'), [0.9, 0.9]))

    def test_high_star_without_text_uses_no_comment_gratitude(self):
        for text in ('', '   ', '\n'):
            self.assertEqual(
                'здравствуйте спасибо за оценку до свидания',
                self._answer(_comment(5, text), [0.9, 0.0]))

    def test_three_stars_with_and_without_text(self):
        self.assertEqual(
            'здравствуйте учтем до свидания',
            self._answer(_comment(3, 'есть текст'), []))
        self.assertEqual(
            'здравствуйте без текста до свидания',
            self._answer(_comment(3, ''), []))

    def test_low_star_with_text_apologizes_and_examines(self):
        self.assertEqual(
            'здравствуйте извините разберемся до свидания',
            self._answer(_comment(2, 'есть текст'), [0.9]))

    def test_low_star_with_text_can_use_star_text(self):
        self.assertEqual(
            'здравствуйте очень жаль разберемся до свидания',
            self._answer(_comment(1, 'есть текст'), [0.1]))

    def test_low_star_without_text_does_not_examine(self):
        self.assertEqual(
            'здравствуйте извините до свидания',
            self._answer(_comment(2, '   '), [0.9]))

    def test_generate_answer_substitutes_brand(self):
        answers = _answers()
        answers['goodbye'] = ['до свидания, $brand$']
        generator = ProbabilisticGenerator(answers, {BRAND: 'Рога'})
        self.assertEqual(
            'здравствуйте учтем до свидания, Рога',
            generator.generate_answer(_comment(3, 'есть текст')))


if __name__ == '__main__':
    unittest.main()
