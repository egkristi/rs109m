"""Shared test fixtures."""

from collections.abc import Callable

import pytest

from tests.fakes import LOGGED_CONFIG, FakeBuoy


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
