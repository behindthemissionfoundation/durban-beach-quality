"""Safe to Swim engine: samples, weather, scoring and baselines."""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = tomllib.loads((ROOT / 'settings.toml').read_text())
