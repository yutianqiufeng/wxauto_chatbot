from __future__ import annotations

import os
from pathlib import Path

from openai import OpenAI


ROOT_DIR = Path(__file__).resolve().parents[2]
DEMO_DATA_DIR = ROOT_DIR / "src" / "demo_data"


def ensure_demo_data_dir() -> None:
    DEMO_DATA_DIR.mkdir(parents=True, exist_ok=True)


def demo_data_path(name: str) -> Path:
    ensure_demo_data_dir()
    return DEMO_DATA_DIR / name


def get_deepseek_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing DEEPSEEK_API_KEY environment variable.")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    return OpenAI(api_key=api_key, base_url=base_url)
