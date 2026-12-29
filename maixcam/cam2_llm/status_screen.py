"""Readable MaixCAM2 status screen: resources, phase, live generation."""

import threading
import time
import traceback

from maix import display, image

from generation_board import GenerationBoard
from generation_view import GenerationView
from resource_meter import ResourceMeter
from resource_snapshot import ResourceSnapshot


class StatusScreen:
    """Own the display on a background thread so HTTP can block on main."""

    def __init__(self, board: GenerationBoard, meter: ResourceMeter) -> None:
        self._board = board
        self._meter = meter
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="cam2-screen", daemon=True)

    def start(self) -> None:
        """Open the display loop. Safe if the panel is missing."""
        self._thread.start()

    def _run(self) -> None:
        try:
            disp = display.Display()
        except Exception:
            print("display unavailable\n" + traceback.format_exc(), flush=True)
            return
        print("display", disp.width(), disp.height(), flush=True)
        while not self._stop.is_set():
            view = self._board.snapshot()
            resources = self._meter.snapshot()
            disp.show(self._draw(disp.width(), disp.height(), view, resources))
            time.sleep(0.4)

    def _draw(
        self,
        width: int,
        height: int,
        view: GenerationView,
        resources: ResourceSnapshot,
    ) -> image.Image:
        img = image.Image(width, height)
        img.draw_rect(0, 0, width, height, color=_rgb(12, 16, 28), thickness=-1)
        img.draw_string(12, 8, "WelcomeBot CAM2 LLM", color=_rgb(236, 240, 246), scale=1.5)
        self._bars(img, width, resources)
        phase_color = _rgb(230, 90, 90) if view.phase == "erreur" else _rgb(240, 190, 70)
        img.draw_string(12, 136, "phase: " + view.phase, color=phase_color, scale=1.3)
        if view.detail != "":
            img.draw_string(12, 162, view.detail[:70], color=_rgb(168, 180, 196), scale=1.1)
        img.draw_string(12, 188, "generation", color=_rgb(80, 200, 220), scale=1.2)
        y = 214
        for line in _wrap(view.live_text, 52)[-10:]:
            img.draw_string(12, y, line, color=_rgb(236, 240, 246), scale=1.15)
            y += 24
        return img

    def _bars(self, img: image.Image, width: int, resources: ResourceSnapshot) -> None:
        self._bar(img, 12, 38, width - 24, "RAM", resources.ram_used_mb, resources.ram_total_mb, "Mo")
        self._bar(img, 12, 60, width - 24, "CMM", resources.cmm_used_mb, resources.cmm_total_mb, "Mo")
        self._bar(img, 12, 82, width - 24, "CPU", resources.cpu_pct, 100, "%")
        npu_label = "NPU " + str(resources.npu_mhz) + "MHz"
        self._bar(img, 12, 104, width - 24, npu_label, resources.npu_pct, 100, "%")

    def _bar(
        self,
        img: image.Image,
        x: int,
        y: int,
        width: int,
        label: str,
        used: int,
        total: int,
        unit: str,
    ) -> None:
        img.draw_string(x, y, label, color=_rgb(168, 180, 196), scale=1.0)
        bar_x = x + 118
        bar_w = max(40, width - 250)
        img.draw_rect(bar_x, y + 4, bar_w, 12, color=_rgb(36, 44, 60), thickness=-1)
        ratio = 0.0 if total <= 0 else min(1.0, used / total)
        fill = int(bar_w * ratio)
        color = _rgb(90, 200, 130) if ratio < 0.85 else _rgb(240, 190, 70)
        if fill > 0:
            img.draw_rect(bar_x, y + 4, fill, 12, color=color, thickness=-1)
        caption = str(used) + "/" + str(total) + " " + unit
        img.draw_string(bar_x + bar_w + 8, y, caption, color=_rgb(236, 240, 246), scale=1.0)


def _rgb(red: int, green: int, blue: int) -> image.Color:
    return image.Color.from_rgb(red, green, blue)


def _wrap(text: str, width: int) -> list[str]:
    if text == "":
        return ["(en attente)"]
    lines: list[str] = []
    for raw in text.replace("\r", "").split("\n"):
        chunk = raw
        while len(chunk) > width:
            lines.append(chunk[:width])
            chunk = chunk[width:]
        lines.append(chunk)
    return lines
