"""Shared pytest fixtures for the backend unit tests.

The backend modules build all of their config-file paths from the ``APPDATA``
environment variable. The fixtures here point ``APPDATA`` at a per-test
temporary directory so the read/write/add/delete round-trips can be exercised
against real files without touching a developer's actual Reqable install.
"""
import os
import sys

import pytest

SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


@pytest.fixture
def appdata(tmp_path, monkeypatch):
    """Point ``APPDATA`` at a temporary directory and return that path."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path
