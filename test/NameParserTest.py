import sys
import unittest

sys.path.append('.')

from source.NameParser import NameParser


class NameParserTest(unittest.TestCase):

    def setUp(self):
        self.parser = NameParser()

    def test_empty_name(self):
        self.assertEqual('', self.parser.get_name(None))
        self.assertEqual('', self.parser.get_name(''))
        self.assertEqual('', self.parser.get_name('   '))

    def test_uses_first_word_and_capitalizes_it(self):
        self.assertEqual('Иван', self.parser.get_name('иван петров'))

    def test_unknown_word_is_not_a_name(self):
        self.assertEqual('', self.parser.get_name('товар'))


if __name__ == '__main__':
    unittest.main()
