"""Unit tests for backend.utils.

The process-management helpers shell out to Windows-only executables and use
the Windows-only ``subprocess.CREATE_NO_WINDOW`` flag, so the tests patch
``subprocess`` (and add the flag when running off Windows) to exercise the
logic cross-platform.
"""
import os
import subprocess
import types

import pytest

from backend import utils


@pytest.fixture(autouse=True)
def _create_no_window(monkeypatch):
    """Ensure the Windows-only flag exists so the helpers can be called."""
    monkeypatch.setattr(subprocess, "CREATE_NO_WINDOW", 0, raising=False)


def test_get_reqable_dir(appdata):
    assert utils.get_reqable_dir() == os.path.join(str(appdata), "Reqable")


def test_check_reqable_installed_false(appdata):
    assert utils.check_reqable_installed() is False


def test_check_reqable_installed_true(appdata):
    os.makedirs(os.path.join(str(appdata), "Reqable"))
    assert utils.check_reqable_installed() is True


def test_check_reqable_running_true(monkeypatch):
    def fake_run(*args, **kwargs):
        return types.SimpleNamespace(stdout="C:/path/Reqable.exe\n")

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert utils.check_reqable_running() == {
        "running": True,
        "path": "C:/path/Reqable.exe",
    }


def test_check_reqable_running_not_running(monkeypatch):
    monkeypatch.setattr(
        subprocess, "run", lambda *a, **k: types.SimpleNamespace(stdout="NOT_RUNNING\n")
    )
    assert utils.check_reqable_running() == {"running": False, "path": None}


def test_check_reqable_running_empty_output(monkeypatch):
    monkeypatch.setattr(
        subprocess, "run", lambda *a, **k: types.SimpleNamespace(stdout="   ")
    )
    assert utils.check_reqable_running() == {"running": False, "path": None}


def test_check_reqable_running_exception(monkeypatch):
    def boom(*args, **kwargs):
        raise OSError("nope")

    monkeypatch.setattr(subprocess, "run", boom)
    assert utils.check_reqable_running() == {"running": False, "path": None}


def test_restart_reqable_missing_bat(appdata):
    assert utils.restart_reqable() is False


def test_restart_reqable_success(appdata, monkeypatch):
    bat_dir = os.path.join(str(appdata), "Reqable", "Reqable")
    os.makedirs(bat_dir)
    with open(os.path.join(bat_dir, "restart.bat"), "w", encoding="utf-8") as f:
        f.write("echo hi")

    calls = {}

    def fake_popen(cmd, **kwargs):
        calls["cmd"] = cmd
        return object()

    monkeypatch.setattr(subprocess, "Popen", fake_popen)
    assert utils.restart_reqable() is True
    assert calls["cmd"][0] == "cmd.exe"


def test_restart_reqable_popen_raises(appdata, monkeypatch):
    bat_dir = os.path.join(str(appdata), "Reqable", "Reqable")
    os.makedirs(bat_dir)
    with open(os.path.join(bat_dir, "restart.bat"), "w", encoding="utf-8") as f:
        f.write("echo hi")

    def boom(*args, **kwargs):
        raise OSError("cannot spawn")

    monkeypatch.setattr(subprocess, "Popen", boom)
    assert utils.restart_reqable() is False
