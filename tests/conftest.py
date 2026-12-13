"""Shared test fixtures."""

from collections.abc import Callable

import pytest

from tests.fakes import LOGGED_CONFIG, FakeBuoy


@pytest.fixture(autouse=True)
def plain_output(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep output free of colour codes, whatever the environment says.

    From Python 3.15, argparse colours its messages when the environment asks
    for it, as CI does with FORCE_COLOR=1.
    """
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("PYTHON_COLORS", "0")


@pytest.fixture
def make_buoy() -> Callable[..., FakeBuoy]:
    """Factory for fake buoys; accepts FakeBuoy's keyword arguments."""
    return FakeBuoy


@pytest.fixture
def buoy() -> FakeBuoy:
    """A fake buoy holding the logged config, with the default password."""
    return FakeBuoy()


@pytest.fixture
def logged_config() -> bytes:
    """The 64-byte config captured from a real buoy in logs/rs001.txt."""
    return LOGGED_CONFIG
