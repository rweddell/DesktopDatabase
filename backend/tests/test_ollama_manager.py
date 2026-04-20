"""Tests for ollama_manager startup / shutdown logic."""
import subprocess
import pytest
from unittest.mock import AsyncMock, MagicMock, patch, call

import ollama_manager


# ── ensure_running ────────────────────────────────────────────────────────────

async def test_ensure_running_skips_launch_when_already_up():
    with patch("ollama_manager._is_running", new=AsyncMock(return_value=True)), \
         patch("ollama_manager.subprocess.Popen") as mock_popen:
        await ollama_manager.ensure_running()
        mock_popen.assert_not_called()


async def test_ensure_running_launches_ollama_when_not_running():
    responses = [False, False, True]  # not running → not running → ready

    with patch("ollama_manager._is_running", new=AsyncMock(side_effect=responses)), \
         patch("ollama_manager.subprocess.Popen") as mock_popen, \
         patch("ollama_manager.asyncio.sleep", new=AsyncMock()):
        mock_process = MagicMock()
        mock_popen.return_value = mock_process

        await ollama_manager.ensure_running()

        mock_popen.assert_called_once()
        args = mock_popen.call_args[0][0]
        assert args == ["ollama", "serve"]


async def test_ensure_running_raises_when_ollama_not_on_path():
    with patch("ollama_manager._is_running", new=AsyncMock(return_value=False)), \
         patch("ollama_manager.subprocess.Popen", side_effect=FileNotFoundError):
        with pytest.raises(RuntimeError, match="executable was not found"):
            await ollama_manager.ensure_running()


async def test_ensure_running_raises_on_startup_timeout():
    with patch("ollama_manager._is_running", new=AsyncMock(return_value=False)), \
         patch("ollama_manager.subprocess.Popen") as mock_popen, \
         patch("ollama_manager.asyncio.sleep", new=AsyncMock()), \
         patch("ollama_manager.STARTUP_TIMEOUT", 0):
        mock_popen.return_value = MagicMock()
        with pytest.raises(RuntimeError, match="did not respond"):
            await ollama_manager.ensure_running()


# ── shutdown ──────────────────────────────────────────────────────────────────

def test_shutdown_terminates_process_we_started():
    mock_proc = MagicMock()
    mock_proc.poll.return_value = None  # still running

    ollama_manager._process = mock_proc
    ollama_manager.shutdown()

    mock_proc.terminate.assert_called_once()
    assert ollama_manager._process is None


def test_shutdown_is_noop_when_we_did_not_start_it():
    ollama_manager._process = None
    ollama_manager.shutdown()  # should not raise
