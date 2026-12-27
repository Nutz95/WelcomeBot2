/**Final advice and the salon map with named pins.*/

import { fillLines } from "./sentence_lines.js";
import { escapeXml } from "./xml_text.js";

const MAP_WIDTH = 100;
const MAP_HEIGHT = 72;

export class FinishPanel {
  /**Bind the finish section that replaces the answer chips.*/

  constructor() {
    this._root = document.getElementById("finish-panel");
    this._advice = document.getElementById("finish-advice");
    this._mapLabel = document.getElementById("finish-map-label");
    this._map = document.getElementById("finish-map");
    this._pinsKey = "";
    this._adviceKey = "";
    this._shown = false;
    this._lastPins = [];
    if (this._map && window.ResizeObserver) {
      this._resize = new ResizeObserver(() => this._redraw());
      this._resize.observe(this._map);
    }
  }

  /**Show advice and named pins on finish; hide everything otherwise.*/
  render(snapshot) {
    const visible = snapshot.phase === "finish";
    if (visible !== this._shown) {
      this._shown = visible;
      this._root.hidden = !visible;
    }
    if (!visible) {
      return;
    }
    this._paintAdvice(snapshot.advice);
    this._mapLabel.textContent = snapshot.finish_map_label;
    this._lastPins = snapshot.stand_pins;
    this._renderStands(snapshot.stand_pins);
  }

  _redraw() {
    if (!this._shown) {
      return;
    }
    this._pinsKey = "";
    this._renderStands(this._lastPins);
  }

  _paintAdvice(advice) {
    if (advice === this._adviceKey) {
      return;
    }
    this._adviceKey = advice;
    fillLines(this._advice, advice);
  }

  _renderStands(pins) {
    const view = this._viewSize();
    const key = `${view.width.toFixed(1)}:${pins.map((pin) => `${pin.index}:${pin.title}:${pin.x}:${pin.y}`).join("|")}`;
    if (key === this._pinsKey) {
      return;
    }
    this._pinsKey = key;
    this._map.innerHTML = _mapSvg(pins, view);
  }

  _viewSize() {
    const box = this._map.getBoundingClientRect();
    if (box.width < 8 || box.height < 8) {
      return { width: MAP_WIDTH, height: MAP_HEIGHT };
    }
    return {
      width: Math.max(MAP_WIDTH, MAP_HEIGHT * (box.width / box.height)),
      height: MAP_HEIGHT,
    };
  }
}

function _mapSvg(pins, view) {
  const marks = pins.map((pin, order) => _pinSvg(pin, order, view)).join("");
  const midX = view.width / 2;
  const midY = view.height / 2;
  return [
    `<svg viewBox="0 0 ${view.width.toFixed(1)} ${view.height}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Plan du salon">`,
    `<rect x="1" y="1" width="${(view.width - 2).toFixed(1)}" height="${view.height - 2}" rx="3" class="floorplan-hall" />`,
    `<line x1="8" y1="${midY.toFixed(1)}" x2="${(view.width - 8).toFixed(1)}" y2="${midY.toFixed(1)}" class="floorplan-aisle" />`,
    `<line x1="${midX.toFixed(1)}" y1="6" x2="${midX.toFixed(1)}" y2="${(view.height - 6).toFixed(1)}" class="floorplan-aisle" />`,
    `<rect x="${(midX - 8).toFixed(1)}" y="${view.height - 6}" width="16" height="5" class="floorplan-entry" />`,
    marks,
    "</svg>",
  ].join("");
}

function _zoneColor(order) {
  const name = `--zone-${(order % 4) + 1}`;
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function _pinSvg(pin, order, view) {
  const cx = pin.x * view.width;
  const cy = pin.y * view.height;
  const color = _zoneColor(order);
  const onLeft = cx > view.width * 0.58;
  const tx = onLeft ? cx - 5.4 : cx + 5.4;
  const anchor = onLeft ? "end" : "start";
  return [
    "<g>",
    `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="2.4" fill="${color}" stroke="#163028" stroke-width="0.6" />`,
    `<text x="${tx.toFixed(1)}" y="${cy.toFixed(1)}" text-anchor="${anchor}" dominant-baseline="middle" class="floorplan-pin-name">${escapeXml(pin.title)}</text>`,
    "</g>",
  ].join("");
}

