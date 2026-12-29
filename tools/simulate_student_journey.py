"""Drive one WelcomeBot visit: wait for strategy, then random choices until finish."""

from pathlib import Path
import json
import random
import sys as py_sys
import time
import urllib.error
import urllib.request

from journey_report import JourneyReport
from session_choice_pick import pick_zone


def main() -> None:
    """Poll /api/session and post random zones until the visit finishes."""
    if len(py_sys.argv) not in {3, 4}:
        raise SystemExit("usage: simulate_student_journey.py http://127.0.0.1:8010 seed [report.json]")
    base = py_sys.argv[1].rstrip("/")
    rng = random.Random(int(py_sys.argv[2]))
    report_path = Path(py_sys.argv[3]) if len(py_sys.argv) == 4 else None
    started = time.monotonic()
    steps: list[str] = []
    deadline = started + 3600
    while time.monotonic() < deadline:
        state = _get_session(base)
        phase = str(state.get("phase", ""))
        _note(steps, phase, state)
        if phase == "finish":
            _write_report(report_path, base, started, state, steps)
            return
        if phase == "preparing":
            time.sleep(1.0)
            continue
        zone = pick_zone(state, rng)
        if zone is None:
            _activity(base)
            time.sleep(0.4)
            continue
        _choose(base, zone)
        time.sleep(0.3)
    raise SystemExit("journey timed out")


def _get_session(base: str) -> dict[str, str]:
    request = urllib.request.Request(base + "/api/session")
    with urllib.request.urlopen(request, timeout=10) as response:
        loaded = json.loads(response.read().decode("utf-8"))
    if not isinstance(loaded, dict):
        raise RuntimeError("session payload is not an object")
    return loaded


def _choose(base: str, zone: int) -> None:
    body = json.dumps({"zone": zone}).encode("utf-8")
    request = urllib.request.Request(
        base + "/api/session/choose",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        response.read()


def _activity(base: str) -> None:
    request = urllib.request.Request(base + "/api/session/activity", method="POST")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            response.read()
    except urllib.error.HTTPError:
        return


def _note(steps: list[str], phase: str, state: dict[str, str]) -> None:
    title = state.get("title")
    label = title if isinstance(title, str) else ""
    line = phase + " | " + label
    if steps and steps[-1] == line:
        return
    steps.append(line)
    print(line, flush=True)


def _write_report(
    path: Path | None,
    base: str,
    started: float,
    state: dict[str, str],
    steps: list[str],
) -> None:
    report = JourneyReport(
        base_url=base,
        elapsed_sec=round(time.monotonic() - started, 1),
        advice=str(state.get("advice", "")),
        history=_history_lines(state),
        stands=_stand_titles(state),
        steps=list(steps),
    )
    text = report.to_json()
    print(text, flush=True)
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


def _history_lines(state: dict[str, str]) -> list[str]:
    history = state.get("history")
    if not isinstance(history, list):
        return []
    lines: list[str] = []
    for item in history:
        if not isinstance(item, dict):
            continue
        prompt = item.get("prompt")
        choice = item.get("choice_label")
        if isinstance(prompt, str) and isinstance(choice, str):
            lines.append(prompt + " → " + choice)
    return lines


def _stand_titles(state: dict[str, str]) -> list[str]:
    pins = state.get("stand_pins")
    if not isinstance(pins, list):
        return []
    titles: list[str] = []
    for item in pins:
        if isinstance(item, dict) and isinstance(item.get("title"), str):
            titles.append(item["title"])
    return titles


if __name__ == "__main__":
    main()
