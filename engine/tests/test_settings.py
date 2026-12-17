import tomllib
from pathlib import Path

import pytest
from pydantic import ValidationError

from swimrisk.settings import CONFIG_DIR, DATA_ENV_VAR, REPO_ROOT, data_dir, load_settings, load_sources


def test_project_settings_and_sources_load():
    s = load_settings()
    assert s.thresholds.unsafe_ecoli == 500
    assert s.decision.warn_above == pytest.approx(1 / 6)
    assert {"city_site", "city_pdf", "open_meteo", "cwqm"} <= set(load_sources())


def _write(tmp_path: Path, change) -> Path:
    data = tomllib.loads((CONFIG_DIR / "settings.toml").read_text())
    change(data)
    lines = []
    for section, values in data.items():
        lines.append(f"[{section}]")
        for k, v in values.items():
            lines.append(f"{k} = {v!r}" if not isinstance(v, str) else f'{k} = "{v}"')
    path = tmp_path / "settings.toml"
    path.write_text("\n".join(lines).replace("datetime.date(", "").replace("'", '"'))
    return path


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["thresholds"].update(unsafe_ecoli=-1),
        lambda d: d["forecast"].update(timezone="Mars/Olympus"),
        lambda d: d["forecast"].update(horizon_days=30),
        lambda d: d["decision"].update(miss_cost=0),
        lambda d: d["thresholds"].update(typo_key=1),
        lambda d: d["grade"].update(excellent_p95=900),
    ],
)
def test_bad_settings_are_refused(tmp_path, change):
    with pytest.raises((ValidationError, ValueError)):
        load_settings(_write(tmp_path, change))


def test_locked_test_must_follow_development(tmp_path):
    path = tmp_path / "s.toml"
    text = (
        (CONFIG_DIR / "settings.toml")
        .read_text()
        .replace('locked_test_start = "2027-01-01"', 'locked_test_start = "2023-01-01"')
    )
    path.write_text(text)
    with pytest.raises(ValidationError):
        load_settings(path)


def test_data_folder_can_move_for_servers(tmp_path):
    assert data_dir({}) == REPO_ROOT / "data"
    assert data_dir({DATA_ENV_VAR: str(tmp_path)}) == tmp_path
    with pytest.raises(ValueError, match="absolute"):
        data_dir({DATA_ENV_VAR: "relative/path"})
