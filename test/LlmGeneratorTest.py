import sys
import unittest
from unittest.mock import MagicMock

sys.path.append('.')

from source.Comment import Comment
from source.answerGenerators.LlmGenerator import LlmGenerator
from source.certs import RUSSIAN_TRUSTED_ROOT_SHA256, bundled_ca_bundle, bundled_ca_sha256


class LlmGeneratorTest(unittest.TestCase):

    def test_bundled_ca_is_russian_trusted_root(self):
        self.assertEqual(RUSSIAN_TRUSTED_ROOT_SHA256, bundled_ca_sha256())

    def test_llm_uses_bundled_ca_by_default(self):
        generator = LlmGenerator({"system": "system", "credentials": "dGVzdA=="}, {})
        self.assertEqual(bundled_ca_bundle(), generator.chain.middle[0].ca_bundle_file)

    def test_llm_ca_bundle_file_replaces_bundled_ca(self):
        generator = LlmGenerator(
            {"system": "system", "credentials": "dGVzdA==", "ca_bundle_file": "custom.pem"},
            {},
        )
        self.assertEqual("custom.pem", generator.chain.middle[0].ca_bundle_file)

    def test_get_answer_sends_comment_fields(self):
        generator = LlmGenerator({"system": "system", "credentials": "dGVzdA=="}, {})
        generator.chain = MagicMock()
        generator.chain.invoke.return_value = 'готовый ответ'
        comment = Comment('sku', 4, 'норм', None, 0, 'Наушники', 'wb', 'Галина', 'normal', '1')
        self.assertEqual('готовый ответ', generator.get_answer(comment))
        generator.chain.invoke.assert_called_once_with({
            'user_input': 'star = 4\ncomment = норм\nname = Наушники\nclient_name = Галина',
        })


if __name__ == '__main__':
    unittest.main()

