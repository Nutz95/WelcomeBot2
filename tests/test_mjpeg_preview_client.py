"""MJPEG parser keeps complete JPEG frames, and the client reconnects after a close."""

import time

from tests.fakes.fake_mjpeg_opener import FakeMjpegOpener
from tests.fakes.fake_mjpeg_stream import FakeMjpegStream
from tests.fakes.fake_sleeper import FakeSleeper
from welcomebot.mjpeg_frame_parser import MjpegFrameParser
from welcomebot.mjpeg_preview_client import MjpegPreviewClient
from welcomebot.null_preview_source import NullPreviewSource
from welcomebot.preview_sample import PreviewSample

_JPEG = b"\xff\xd8one\xff\xd9"


def test_parser_publishes_the_latest_complete_jpeg() -> None:
    parser = MjpegFrameParser()
    first = b"\xff\xd8one\xff\xd9"
    second = b"\xff\xd8two\xff\xd9"
    buffer = bytearray(b"xxxx" + first + second + b"\xff\xd8par")
    latest = parser.ingest(buffer)
    assert bytes(buffer) == b"\xff\xd8par"
    assert latest == second


def test_parser_keeps_complete_frames_before_capping_a_large_tail() -> None:
    parser = MjpegFrameParser()
    frame = b"\xff\xd8ok\xff\xd9"
    buffer = bytearray(frame + b"\xff\xd8" + (b"x" * 2_000_001))
    latest = parser.ingest(buffer)
    assert latest == frame
    assert buffer == bytearray()


def test_null_preview_source_returns_an_empty_atomic_sample() -> None:
    preview = NullPreviewSource()
    preview.start()
    sample = preview.latest()
    assert sample.jpeg is None
    assert sample.generation == 0
    preview.stop()


def test_client_publishes_one_atomic_jpeg_sample() -> None:
    sleeper = FakeSleeper()
    opener = FakeMjpegOpener([FakeMjpegStream([_JPEG])])
    client = MjpegPreviewClient("http://cam.example/stream", opener, sleeper)
    client.start()
    sample = _wait_for_generation(client, 1)
    assert sample.jpeg == _JPEG
    assert sample.generation == 1
    client.stop()


def test_open_fault_sleeps_before_reconnect() -> None:
    sleeper = FakeSleeper()
    opener = FakeMjpegOpener([FakeMjpegStream([_JPEG])], faults=1)
    client = MjpegPreviewClient("http://cam.example/stream", opener, sleeper)
    client.start()
    assert sleeper.wait_for_sleep() is True
    assert sleeper.seconds == [1.0]
    assert opener.opens == 1
    sleeper.release()
    sample = _wait_for_generation(client, 1)
    assert sample.jpeg == _JPEG
    assert opener.opens == 2
    client.stop()


def test_clean_stream_close_sleeps_before_reconnect() -> None:
    sleeper = FakeSleeper()
    second = b"\xff\xd8two\xff\xd9"
    opener = FakeMjpegOpener([FakeMjpegStream([_JPEG]), FakeMjpegStream([second])])
    client = MjpegPreviewClient("http://cam.example/stream", opener, sleeper)
    client.start()
    first = _wait_for_generation(client, 1)
    assert first.jpeg == _JPEG
    assert sleeper.wait_for_sleep() is True
    assert sleeper.seconds == [1.0]
    assert opener.opens == 1
    sleeper.release()
    again = _wait_for_generation(client, 2)
    assert again.jpeg == second
    assert opener.opens == 2
    client.stop()


def _wait_for_generation(client: MjpegPreviewClient, generation: int) -> PreviewSample:
    for _ in range(100):
        sample = client.latest()
        if sample.generation >= generation:
            return sample
        time.sleep(0.02)
    raise AssertionError("preview generation did not advance")
