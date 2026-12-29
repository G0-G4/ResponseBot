import importlib
import sqlite3
import ssl
import sys
import tempfile
from pathlib import Path

from source.Accepter import Accepter
from source.Comment import Comment
from source.NameParser import NameParser
from source.Writers import CsvWriter, SqliteWriter
from source.answerGenerators.Constants import BRAND
from source.answerGenerators.CustomGenerator import CustomGenerator
from source.answerGenerators.ListGenerator import ListGenerator
from source.answerGenerators.LlmGenerator import LlmGenerator
from source.answerGenerators.ProbabilisticGenerator import ProbabilisticGenerator
from source.certs import RUSSIAN_TRUSTED_ROOT_SHA256, bundled_ca_bundle, bundled_ca_sha256

_MODULES = (
    "gigachat",
    "gigachat.settings",
    "langchain_community.chat_models.gigachat",
    "langchain_core.prompts",
    "playwright.sync_api",
    "pymorphy3",
    "pymorphy3_dicts_ru",
    "requests",
    "schedule",
    "spintax",
    "source.Accepter",
    "source.Api",
    "source.ArgParser",
    "source.Bots",
    "source.Comment",
    "source.NameParser",
    "source.Writers",
    "source.answerGenerators",
    "source.answerGenerators.LlmGenerator",
    "source.api.AvitoApi",
    "source.api.AvitoChat",
    "source.api.OzonApi",
    "source.api.WildberriesApi",
    "source.certs",
    "source.updaters",
)

_LIST_ANSWERS = {"normal": {"5": ["спасибо за отзыв"]}}
_PROBABILISTIC_ANSWERS = {
    "greetings": ["здравствуйте"],
    "5": ["отлично"],
    "4": ["хорошо"],
    "3": ["учтем"],
    "3 no comment": ["учтем"],
    "2": ["жаль"],
    "1": ["жаль"],
    "gratitude": ["спасибо"],
    "gratitude no comment": ["спасибо"],
    "main": ["рады"],
    "recommendations": ["возвращайтесь"],
    "apologies": ["извините"],
    "examination": ["разберемся"],
    "goodbye": ["до свидания"],
}


def _comment() -> Comment:
    return Comment("sku", 5, "хороший товар", "спасибо", 0, "Анна", "shop", "Анна", "normal", "1")


def _check_imports() -> str:
    for name in _MODULES:
        importlib.import_module(name)
    return str(len(_MODULES))


def _check_certificate() -> str:
    path = Path(bundled_ca_bundle())
    if getattr(sys, "frozen", False) and not path.is_relative_to(Path(sys._MEIPASS)):
        raise RuntimeError(f"сертификат лежит вне сборки: {path}")
    digest = bundled_ca_sha256()
    if digest != RUSSIAN_TRUSTED_ROOT_SHA256:
        raise RuntimeError(f"не тот сертификат, sha256 {digest}")
    ssl.create_default_context(cafile=str(path))
    return str(path)


def _check_gigachat_endpoint() -> str:
    from gigachat.settings import AUTH_URL, BASE_URL

    if BASE_URL != "https://api.giga.chat/v1":
        raise RuntimeError(f"базовый адрес {BASE_URL}")
    if AUTH_URL != "https://ngw.devices.sberbank.ru:9443/api/v2/oauth":
        raise RuntimeError(f"адрес токена {AUTH_URL}")
    return BASE_URL


def _check_pymorphy() -> str:
    parsed = NameParser().get_name("анна")
    if parsed != "Анна":
        raise RuntimeError(f"имя разобрано как {parsed!r}")
    return parsed


def _check_generators() -> str:
    comment = _comment()
    listed = ListGenerator(_LIST_ANSWERS, {BRAND: "Магазин"}).generate_answer(comment)
    if listed != "спасибо за отзыв":
        raise RuntimeError(f"список дал {listed!r}")
    probabilistic = ProbabilisticGenerator(_PROBABILISTIC_ANSWERS, {BRAND: "Магазин"}).generate_answer(comment)
    if not probabilistic.strip():
        raise RuntimeError("вероятностный генератор вернул пустой ответ")

    class _Fixed:
        def get_answer(self, comment: Comment) -> str:
            return "свой ответ"

    custom = CustomGenerator({}, {}, _Fixed()).generate_answer(comment)
    if custom != "свой ответ":
        raise RuntimeError(f"свой генератор дал {custom!r}")
    return "list, probabilistic, custom"


def _check_accepter() -> str:
    comment = _comment()
    accepter = Accepter(4, {"брак"})
    if not accepter.accept(comment):
        raise RuntimeError("обычный отзыв отклонён")
    comment.comment = "сплошной брак"
    if accepter.accept(comment):
        raise RuntimeError("отзыв со стоп-словом принят")
    return "стоп-слова"


def _check_writers() -> str:
    comment = _comment()
    with tempfile.TemporaryDirectory() as directory:
        base = str(Path(directory) / "answers")
        csv_writer = CsvWriter(base)
        with csv_writer:
            csv_writer.write(comment)
        csv_path = Path(base + ".csv")
        if "спасибо" not in csv_path.read_text(encoding="utf-8"):
            raise RuntimeError("csv не содержит ответ")
        sqlite_writer = SqliteWriter(base)
        with sqlite_writer:
            sqlite_writer.write(comment)
        connection = sqlite3.connect(base + ".db")
        try:
            row = connection.execute("SELECT answer FROM comments").fetchone()
        finally:
            connection.close()
        if row != ("спасибо",):
            raise RuntimeError(f"sqlite вернул {row!r}")
    return "csv, sqlite"


def _check_llm_wiring() -> str:
    generator = LlmGenerator({"system": "system", "credentials": "dGVzdA=="}, {})
    chat = generator.chain.middle[0]
    if chat.ca_bundle_file != bundled_ca_bundle():
        raise RuntimeError(f"сертификат клиента {chat.ca_bundle_file}")
    if chat.model != "GigaChat-2":
        raise RuntimeError(f"модель {chat.model}")
    return chat.model


_CHECKS = (
    ("импорты", _check_imports),
    ("сертификат Минцифры", _check_certificate),
    ("адрес GigaChat", _check_gigachat_endpoint),
    ("словари pymorphy", _check_pymorphy),
    ("генераторы ответов", _check_generators),
    ("фильтр отзывов", _check_accepter),
    ("запись csv и sqlite", _check_writers),
    ("клиент GigaChat", _check_llm_wiring),
)


def _use_utf8_stdio() -> None:
    """Английская консоль Windows использует cp1252 и роняет печать кириллицы."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def run_win_test() -> int:
    """Проверить импорты и вшитые файлы. Сеть и браузер не используются."""
    _use_utf8_stdio()
    failed = 0
    for name, check in _CHECKS:
        try:
            detail = check()
        except Exception as error:
            failed += 1
            print(f"win-test: {name}: ошибка: {error}")
            continue
        suffix = f" ({detail})" if detail else ""
        print(f"win-test: {name}: ок{suffix}")
    if failed:
        print(f"win-test: ошибок {failed}")
        return 1
    print("win-test: ок")
    return 0
