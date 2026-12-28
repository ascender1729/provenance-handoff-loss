"""Read the OpenRouter key without ever printing or persisting it."""

import os
import subprocess


def get_key():
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if k:
        return k
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "[Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY','User')"],
        capture_output=True, text=True, timeout=30,
    )
    k = out.stdout.strip()
    if not k:
        raise RuntimeError("OPENROUTER_API_KEY not found in process or user environment")
    return k
