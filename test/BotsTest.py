import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.append('.')

from source.Api import NonRetryableApiError
from source.Bots import Bot
from source.Comment import Comment


def _comment(text):
    return Comment('sku', 5, text, None, 0, 'Товар', 'wb', 'Анна', 'normal', text)


def _bot(comments, maxanswers=10, demo=False, accept=True):
    api = MagicMock()
    api.comments.return_value = comments
    generator = MagicMock()
    generator.generate_answer.return_value = 'ответ'
    accepter = MagicMock()
    if isinstance(accept, list):
        accepter.accept.side_effect = accept
    else:
        accepter.accept.return_value = accept
    writer = MagicMock()
    bot = Bot(api, generator, accepter, maxanswers, writer, demo=demo)
    return bot, api, generator, writer


@patch('source.Bots.time.sleep')
class BotProcessTest(unittest.TestCase):

    def test_skipped_comment_is_not_answered_or_saved(self, _sleep):
        comments = [_comment('a'), _comment('b'), _comment('c')]
        bot, api, generator, writer = _bot(comments, accept=[False, True, False])
        bot.process()
        api.answer.assert_called_once_with(comments[1])
        generator.generate_answer.assert_called_once_with(comments[1])
        writer.write.assert_called_once_with(comments[1])

    def test_skipped_comment_does_not_consume_limit(self, _sleep):
        comments = [_comment('a'), _comment('b'), _comment('c')]
        bot, api, _, writer = _bot(comments, maxanswers=1, accept=[False, True, True])
        bot.process()
        api.answer.assert_called_once_with(comments[1])
        writer.write.assert_called_once_with(comments[1])

    def test_dry_run_saves_answer_without_sending(self, _sleep):
        comments = [_comment('a')]
        bot, api, _, writer = _bot(comments, demo=True)
        bot.process()
        api.answer.assert_not_called()
        writer.write.assert_called_once_with(comments[0])
        self.assertEqual('ответ', comments[0].answer)

    def test_send_error_is_not_saved(self, _sleep):
        comments = [_comment('a')]
        bot, api, _, writer = _bot(comments)
        api.answer.side_effect = NonRetryableApiError('WB API 400')
        with self.assertRaises(RuntimeError):
            bot.process()
        writer.write.assert_not_called()

    def test_stops_at_maxanswers(self, _sleep):
        comments = [_comment(str(i)) for i in range(5)]
        bot, api, _, writer = _bot(comments, maxanswers=2)
        bot.process()
        self.assertEqual(2, api.answer.call_count)
        self.assertEqual(
            [comments[0], comments[1]],
            [call.args[0] for call in writer.write.call_args_list])


if __name__ == '__main__':
    unittest.main()
