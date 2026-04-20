import asyncio
import logging
import subprocess
import sys

import httpx

OLLAMA_URL = "http://localhost:11434"
STARTUP_TIMEOUT = 20
logger = logging.getLogger(__name__)

_process: subprocess.Popen | None = None


async def _is_running() -> bool:
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(f"{OLLAMA_URL}/api/version", timeout=2.0)
            return r.status_code == 200
    except Exception:
        return False


async def ensure_running() -> None:
    """Start 'ollama serve' if Ollama is not already reachable."""
    global _process

    if await _is_running():
        logger.info("Ollama is already running at %s", OLLAMA_URL)
        return

    logger.info("Ollama not detected — launching 'ollama serve'…")

    try:
        _process = subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            # Detach from the parent's console on Windows so it doesn't block
            creationflags=(subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0),
        )
    except FileNotFoundError:
        raise RuntimeError(
            "The 'ollama' executable was not found. "
            "Install Ollama from https://ollama.com and make sure it is on PATH."
        )

    # Wait up to STARTUP_TIMEOUT seconds
    deadline = STARTUP_TIMEOUT * 2  # checks every 0.5 s
    for _ in range(deadline):
        await asyncio.sleep(0.5)
        if await _is_running():
            logger.info("Ollama is ready.")
            return

    raise RuntimeError(
        f"Ollama did not respond within {STARTUP_TIMEOUT}s after launch. "
        "Check that 'ollama serve' works manually."
    )


def shutdown() -> None:
    """Terminate the ollama process if we started it."""
    global _process
    if _process is not None and _process.poll() is None:
        logger.info("Shutting down ollama serve (pid %d)…", _process.pid)
        _process.terminate()
        try:
            _process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _process.kill()
        _process = None
