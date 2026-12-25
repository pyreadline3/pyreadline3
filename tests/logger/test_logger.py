import logging
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from pyreadline3 import logger
from pyreadline3.logger import control, null_handler
from pyreadline3.logger.logger import LOGGER
from pyreadline3.logger.socket_stream import SocketStream


@pytest.fixture(autouse=True)
def clean_logging() -> Iterator[None]:
    logger.stop_logging()
    yield
    logger.stop_logging()


def test_logger_is_named_and_does_not_propagate() -> None:
    assert LOGGER.name == "PYREADLINE"
    assert LOGGER.propagate is False


def test_logger_has_a_handler_which_discards_records() -> None:
    assert any(isinstance(h, null_handler.NULLHandler) for h in LOGGER.handlers)
    null_handler.NULLHandler().emit(logging.makeLogRecord({"msg": "x"}))


def test_start_file_log_writes_the_records_to_the_file(tmp_path: Path) -> None:
    path = tmp_path / "log.txt"
    logger.start_file_log(str(path))
    logger.log("first message")
    logger.stop_file_log()
    assert "first message" in path.read_text()


def test_logged_text_is_written_without_a_bytes_marker(tmp_path: Path) -> None:
    path = tmp_path / "log.txt"
    logger.start_file_log(str(path))
    logger.log("plain message")
    logger.stop_file_log()
    assert path.read_text().strip() == "plain message"


def test_any_character_can_be_logged(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "log.txt"
    logger.start_file_log(str(path))
    logger.log("\u4e2d \U0001f600 \ud83d")
    logger.stop_file_log()
    text = path.read_text(encoding="utf-8").strip()
    assert text == "\u4e2d \U0001f600 \\ud83d"
    assert capsys.readouterr().err == ""


def test_starting_the_file_log_twice_keeps_the_first_file(tmp_path: Path) -> None:
    first, second = tmp_path / "a.txt", tmp_path / "b.txt"
    logger.start_file_log(str(first))
    logger.start_file_log(str(second))
    logger.log("message")
    logger.stop_file_log()
    assert "message" in first.read_text()
    assert not second.exists()


def test_stop_file_log_detaches_the_handler(tmp_path: Path) -> None:
    path = tmp_path / "log.txt"
    logger.start_file_log(str(path))
    logger.stop_file_log()
    logger.log("after stop")
    assert "after stop" not in path.read_text()
    assert control.FILE_HANDLER is None


def test_stopping_without_starting_is_harmless() -> None:
    logger.stop_file_log()
    logger.stop_socket_log()
    logger.stop_logging()


def test_log_without_handlers_does_not_fail() -> None:
    logger.log("nobody listens")


def test_socket_log_sends_records_over_udp(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[bytes] = []

    class FakeSocket:
        def sendto(self, data: bytes, address: tuple[str, int]) -> None:
            sent.append(data)
            assert address == ("example.invalid", 1234)

    monkeypatch.setattr(
        "pyreadline3.logger.socket_stream.socket", lambda *a: FakeSocket()
    )
    logger.start_socket_log("example.invalid", 1234)
    logger.log("over the wire")
    assert any(b"over the wire" in data for data in sent)
    logger.stop_socket_log()
    assert control.SOCKET_HANDLER is None


def test_socket_log_is_started_only_once(monkeypatch: pytest.MonkeyPatch) -> None:
    created: list[int] = []

    def factory(host: str, port: int) -> SocketStream:
        created.append(port)
        return SocketStream.__new__(SocketStream)

    monkeypatch.setattr(control, "SocketStream", factory)
    logger.start_socket_log("h", 1)
    logger.start_socket_log("h", 2)
    assert created == [1]


def test_socket_stream_flush_and_close_do_nothing() -> None:
    stream = SocketStream("localhost", 9)
    stream.flush()
    stream.close()


@pytest.mark.parametrize(
    ("value", "level"),
    [
        ("1", 1),
        ("30", logging.WARNING),
        ("info", logging.INFO),
        ("WARNING", logging.WARNING),
        ("yes", logging.DEBUG),
        ("", logging.DEBUG),
    ],
)
def test_any_value_of_the_environment_variable_can_be_imported(
    value: str, level: int
) -> None:
    code = "from pyreadline3.logger.logger import LOGGER; print(LOGGER.level)"
    result = subprocess.run(
        [sys.executable, "-c", code],
        env={**os.environ, "PYREADLINE_LOG": value},
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.stdout.strip(), result.stderr) == (str(level), "")
