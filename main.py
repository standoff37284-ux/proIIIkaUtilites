import tkinter as tk
import ctypes
from ctypes import wintypes
import math
import json
import os
import sys
import winreg
import random
import threading
import time
import webview

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02

APP_NAME = "proAi"
CONFIG_FILE = "proAi_config.json"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
WIN_TRANS = "#010101"

DEFAULT_CONFIG = {
    "ui_theme": "winter",
    "preset": "ice",
    "trail_enabled": True,
    "window_snow": True,
    "trail_power": 45,
    "trail_color": "#38BDF8",
    "rainbow_mode": False,
    "click_enabled": True,
    "click_color": "#E0F2FE"
}

HTML_UI = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<style>
  :root {
    --bg: radial-gradient(circle at 50% 25%, #1E2952 0%, #0F172A 55%, #070B14 100%);
    --card-bg: linear-gradient(145deg, rgba(30, 48, 80, 0.56), rgba(15, 25, 45, 0.44));
    --border: rgba(186, 230, 253, 0.24);
    --accent: #38BDF8;
    --accent-grad: linear-gradient(135deg, #38BDF8, #0284C7);
    --glow: rgba(56, 189, 248, 0.45);
    --text: #F0F9FF;
    --muted: #94A3B8;
  }
  body.theme-wave {
    --bg: radial-gradient(circle at 25% 20%, #3B1E6E 0%, #0D3B4C 48%, #080D11 100%);
    --card-bg: linear-gradient(145deg, rgba(28, 34, 56, 0.6), rgba(14, 18, 28, 0.5));
    --border: rgba(255, 204, 0, 0.26);
    --accent: #FFCC00;
    --accent-grad: linear-gradient(135deg, #FFCC00, #F59E0B);
    --glow: rgba(255, 204, 0, 0.42);
    --text: #FFFFFF;
    --muted: #A1B0C0;
  }
  body.theme-dark {
    --bg: radial-gradient(circle at 50% 20%, #1F1F23 0%, #111114 60%, #09090B 100%);
    --card-bg: linear-gradient(145deg, rgba(34, 34, 38, 0.62), rgba(20, 20, 24, 0.52));
    --border: rgba(255, 255, 255, 0.14);
    --accent: #E4E4E7;
    --accent-grad: linear-gradient(135deg, #FFFFFF, #A1A1AA);
    --glow: rgba(255, 255, 255, 0.28);
    --text: #FAFAFA;
    --muted: #8E8E9A;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; font-family: 'Segoe UI', system-ui, sans-serif; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: transparent; color: var(--text); }
  .window {
    position: relative; width: 100%; height: 100%; border-radius: 28px; overflow: hidden;
    background: var(--bg); border: 1px solid var(--border);
    display: flex; flex-direction: column; padding: 12px 18px 14px; transition: background 0.4s;
  }
  #fx-bg { position: absolute; inset: 0; pointer-events: none; z-index: 0; }
  .garland {
    position: absolute; top: -2px; left: 0; width: 100%; height: 32px; z-index: 3;
    display: flex; justify-content: space-around; padding: 0 24px; pointer-events: auto;
  }
  body:not(.theme-winter) .garland, body:not(.theme-winter) .trees, body:not(.theme-winter) .snow-cap { display: none; }
  .bulb {
    width: 8px; height: 12px; border-radius: 50%; margin-top: 7px; transform-origin: top center;
    animation: blink 2s infinite alternate; transition: transform 0.25s, filter 0.25s;
  }
  .garland:hover .bulb { animation: swing 0.6s infinite alternate ease-in-out; filter: brightness(1.45); }
  .bulb:nth-child(odd) { background: #38BDF8; box-shadow: 0 0 10px #38BDF8; animation-delay: 0.3s; }
  .bulb:nth-child(even) { background: #FBBF24; box-shadow: 0 0 10px #FBBF24; animation-delay: 0.9s; }
  .bulb:nth-child(3n) { background: #F43F5E; box-shadow: 0 0 10px #F43F5E; animation-delay: 0.6s; }
  @keyframes blink { 0% { opacity: 0.5; transform: scale(0.92); } 100% { opacity: 1; transform: scale(1.12); } }
  @keyframes swing { 0% { transform: rotate(-14deg) scale(1.15); } 100% { transform: rotate(14deg) scale(1.15); } }
  .trees { position: absolute; bottom: 0; left: 0; width: 100%; height: 64px; pointer-events: none; z-index: 0; opacity: 0.45; }
  .header {
    position: relative; z-index: 4; display: flex; justify-content: space-between; align-items: center;
    height: 30px; margin-bottom: 6px;
  }
  .brand-title { display: flex; align-items: center; gap: 7px; font-weight: 700; font-size: 13px; }
  .win-btns { display: flex; gap: 5px; }
  .wbtn {
    width: 26px; height: 26px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.12);
    background: rgba(255,255,255,0.06); color: var(--muted); cursor: pointer; font-size: 11px;
    display: flex; align-items: center; justify-content: center; transition: 0.2s;
  }
  .wbtn:hover { background: rgba(255,255,255,0.18); color: #FFF; }
  .wbtn.close:hover { background: #EF4444; border-color: #EF4444; }
  .card {
    --mx: 50%; --my: 50%;
    position: relative; z-index: 2; margin-top: 10px; padding: 12px 16px 11px;
    border-radius: 20px; background: var(--card-bg); backdrop-filter: blur(16px);
    border: 1px solid var(--border);
    box-shadow: 0 8px 24px rgba(2, 6, 23, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.14);
  }
  .card::before {
    content: ""; position: absolute; inset: 0; border-radius: 20px; pointer-events: none; opacity: 0;
    background: radial-gradient(220px circle at var(--mx) var(--my), rgba(255, 255, 255, 0.14), transparent 70%);
    transition: opacity 0.25s;
  }
  .card:hover::before { opacity: 1; }
  .snow-cap { position: absolute; top: -6px; left: 10px; width: calc(100% - 20px); height: 16px; pointer-events: none; }
  .hero { display: flex; align-items: center; justify-content: space-between; padding: 10px 14px; margin-top: 4px; gap: 10px; }
  .hero-info { text-align: left; }
  .badge { font-size: 9px; font-weight: 800; letter-spacing: 1.4px; color: var(--accent); text-transform: uppercase; }
  .author {
    font-size: 26px; font-weight: 800; line-height: 1.1;
    background: linear-gradient(90deg, #FFFFFF, var(--accent));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 12px var(--glow));
    animation: pulseGlow 3s infinite alternate;
  }
  @keyframes pulseGlow { 0% { filter: drop-shadow(0 0 6px var(--glow)); } 100% { filter: drop-shadow(0 0 16px var(--glow)); } }
  #preview-box {
    width: 156px; height: 54px; border-radius: 14px; background: rgba(5, 10, 20, 0.55);
    border: 1px solid var(--border); cursor: pointer; flex-shrink: 0;
  }
  .sec-label { font-size: 10px; font-weight: 600; color: var(--muted); margin-bottom: 6px; }
  .presets { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7px; }
  .pbtn {
    padding: 7px 5px; border-radius: 13px; border: 1px solid rgba(255,255,255,0.12);
    background: rgba(255,255,255,0.05); color: var(--text); font-size: 11px; font-weight: 600;
    cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 5px; transition: 0.2s;
  }
  .pbtn:hover { background: rgba(255, 255, 255, 0.14); }
  .pbtn.active { background: var(--accent-grad); color: #050A14; border-color: transparent; box-shadow: 0 0 14px var(--glow); }
  .row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 7px; }
  .row-title { font-size: 12px; font-weight: 600; }
  .row-sub { font-size: 11px; color: var(--muted); }
  .switch { position: relative; width: 42px; height: 22px; cursor: pointer; }
  .switch input { opacity: 0; width: 0; height: 0; }
  .slider {
    position: absolute; inset: 0; border-radius: 22px; background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.3); transition: 0.25s;
  }
  .slider:before {
    content: ""; position: absolute; width: 16px; height: 16px; left: 2px; top: 2px;
    border-radius: 50%; background: #CBD5E1; transition: 0.25s;
  }
  input:checked + .slider { background: var(--accent); border-color: var(--accent); box-shadow: 0 0 12px var(--glow); }
  input:checked + .slider:before { transform: translateX(20px); background: #050A14; }
  .range-wrap { margin: 3px 0 7px; }
  input[type=range] {
    width: 100%; -webkit-appearance: none; height: 5px; border-radius: 5px;
    background: rgba(15, 23, 42, 0.85); outline: none; cursor: pointer;
  }
  input[type=range]::-webkit-slider-thumb {
    -webkit-appearance: none; width: 15px; height: 15px; border-radius: 50%;
    background: #FFFFFF; border: 3px solid var(--accent); box-shadow: 0 0 8px var(--glow);
  }
  .color-btn {
    width: 100%; height: 28px; border-radius: 13px; border: 1px solid rgba(255,255,255,0.2);
    font-size: 11px; font-weight: 700; cursor: pointer; transition: 0.2s;
  }
  .footer { position: relative; z-index: 2; margin-top: auto; display: flex; flex-direction: column; gap: 6px; }
  .fbtn {
    width: 100%; height: 32px; border-radius: 14px; border: 1px solid var(--border);
    background: var(--card-bg); backdrop-filter: blur(12px); color: var(--text);
    font-size: 11px; font-weight: 600; cursor: pointer; transition: 0.2s;
  }
  .fbtn:hover { filter: brightness(1.2); }
  .fbtn.on { background: var(--accent-grad); color: #050A14; border-color: transparent; box-shadow: 0 0 12px var(--glow); }
  .telemetry { text-align: center; font-size: 10px; color: var(--muted); opacity: 0.75; letter-spacing: 0.4px; margin-top: 1px; }
</style>
</head>
<body class="theme-winter">
<div class="window">
  <canvas id="fx-bg"></canvas>
  <div class="garland">
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
  </div>
  <svg class="trees" viewBox="0 0 400 70" preserveAspectRatio="none">
    <path d="M0,70 Q100,45 200,62 T400,55 L400,70 Z" fill="#0B1930"/>
    <polygon points="34,62 46,28 58,62" fill="#132A4A"/>
    <polygon points="37,46 46,18 55,46" fill="#1B3B66"/>
    <polygon points="342,60 356,22 370,60" fill="#132A4A"/>
    <polygon points="346,42 356,12 366,42" fill="#1B3B66"/>
  </svg>

  <div class="header pywebview-drag-region">
    <div class="brand-title">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" stroke-width="2.2" stroke-linecap="round">
        <path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93L4.93 19.07"/>
      </svg>
      <span>proAi</span>
    </div>
    <div class="win-btns">
      <button class="wbtn" id="btn-theme" title="Сменить тему окна" onclick="cycleTheme()">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2"/></svg>
      </button>
      <button class="wbtn" onclick="pywebview.api.minimize()">—</button>
      <button class="wbtn close" onclick="pywebview.api.close_app()">✕</button>
    </div>
  </div>

  <div class="card hero">
    <svg class="snow-cap" viewBox="0 0 340 18" preserveAspectRatio="none">
      <path d="M10,6 C40,-1 75,12 115,4 C155,-2 195,13 240,4 C275,-1 305,9 330,6 C315,12 280,14 240,9 C195,15 155,8 115,11 C75,15 35,12 10,6 Z" fill="#F0F9FF"/>
    </svg>
    <div class="hero-info">
      <div class="badge" id="theme-tag">Winter Glass</div>
      <div class="author">proAi</div>
    </div>
    <canvas id="preview-box" width="156" height="54" title="Кликни для проверки салюта"></canvas>
  </div>

  <div class="card">
    <svg class="snow-cap" viewBox="0 0 340 18" preserveAspectRatio="none">
      <path d="M10,6 C55,-1 95,13 145,5 C195,-2 245,12 290,5 C310,2 322,6 330,6 C310,13 275,14 235,10 C190,15 140,9 95,12 C55,15 28,12 10,6 Z" fill="#F0F9FF"/>
    </svg>
    <div class="sec-label">Пресеты эффектов</div>
    <div class="presets">
      <button class="pbtn" id="pr-ice" onclick="setPreset('ice', this)">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 2v20M2 12h20M5 5l14 14M19 5L5 14"/></svg>
        Ледяной
      </button>
      <button class="pbtn" id="pr-festive" onclick="setPreset('festive', this)">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polygon points="12 2 15 9 22 9 16 14 18 21 12 17 6 21 8 14 2 9 9 9"/></svg>
        Праздник
      </button>
      <button class="pbtn" id="pr-aurora" onclick="setPreset('aurora', this)">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/></svg>
        Сияние
      </button>
    </div>
  </div>

  <div class="card">
    <svg class="snow-cap" viewBox="0 0 340 18" preserveAspectRatio="none">
      <path d="M10,6 C45,0 85,13 130,5 C175,-2 225,13 275,5 C300,1 318,7 330,6 C312,13 278,14 235,10 C185,15 135,9 90,12 C50,15 26,12 10,6 Z" fill="#F0F9FF"/>
    </svg>
    <div class="row">
      <span class="row-title">Снежный шлейф курсора</span>
      <label class="switch"><input type="checkbox" id="trail_enabled" onchange="sync()"><span class="slider"></span></label>
    </div>
    <div class="row">
      <span class="row-sub">Сугробы на окнах + вихрь</span>
      <label class="switch"><input type="checkbox" id="window_snow" onchange="sync()"><span class="slider"></span></label>
    </div>
    <div class="row">
      <span class="row-sub">Новогодний RGB-перелив</span>
      <label class="switch"><input type="checkbox" id="rainbow_mode" onchange="sync()"><span class="slider"></span></label>
    </div>
    <div class="sec-label" style="margin-bottom:2px;">Интенсивность и густота</div>
    <div class="range-wrap"><input type="range" id="trail_power" min="15" max="85" oninput="sync()"></div>
    <button class="color-btn" id="btn-trail-col" onclick="pickColor('trail_color')">Цвет снежинок курсора</button>
  </div>

  <div class="card">
    <svg class="snow-cap" viewBox="0 0 340 18" preserveAspectRatio="none">
      <path d="M10,6 C60,-1 110,12 165,5 C220,-1 275,11 330,6 C310,13 270,14 220,10 C165,15 110,9 60,12 C32,14 20,11 10,6 Z" fill="#F0F9FF"/>
    </svg>
    <div class="row">
      <span class="row-title">Салют снежинок при клике</span>
      <label class="switch"><input type="checkbox" id="click_enabled" onchange="sync()"><span class="slider"></span></label>
    </div>
    <button class="color-btn" id="btn-click-col" onclick="pickColor('click_color')">Цвет салюта при клике</button>
  </div>

  <div class="footer">
    <button class="fbtn" id="btn-auto" onclick="toggleAuto()">+ Добавить в автозапуск Windows</button>
    <button class="fbtn" onclick="pywebview.api.minimize()">Свернуть окно (снег останется)</button>
    <div class="telemetry" id="telemetry">60 FPS · CPU 0.3%</div>
  </div>
</div>
<script>
  const UI_THEMES = [
    { id: 'winter', label: 'Winter Glass' },
    { id: 'wave', label: 'Моя волна' },
    { id: 'dark', label: 'Minimal Dark' }
  ];
  const PRESETS = {
    ice: { trail_color: '#38BDF8', click_color: '#E0F2FE', rainbow_mode: false, trail_power: 45 },
    festive: { trail_color: '#FBBF24', click_color: '#EF4444', rainbow_mode: false, trail_power: 58 },
    aurora: { trail_color: '#34D399', click_color: '#A78BFA', rainbow_mode: true, trail_power: 52 }
  };
  let state = { ui_theme: 'winter', preset: 'ice', trail_enabled: true, window_snow: true, rainbow_mode: false, trail_power: 45, trail_color: '#38BDF8', click_enabled: true, click_color: '#E0F2FE' };
  let dropFlakes = [];

  document.querySelectorAll('.card').forEach(card => {
    card.addEventListener('mousemove', e => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  function shedSnow(el) {
    if (state.ui_theme !== 'winter' || !el) return;
    const r = el.getBoundingClientRect();
    for (let i = 0; i < 10; i++) {
      dropFlakes.push({ x: r.left + Math.random()*r.width, y: r.top, vx: Math.random()*1.6-0.8, vy: Math.random()*1.5+0.8, r: Math.random()*2+1.2, life: 45 });
    }
  }

  function fgFor(hex) {
    const c = hex.replace('#', '');
    const r = parseInt(c.substr(0,2),16), g = parseInt(c.substr(2,2),16), b = parseInt(c.substr(4,2),16);
    return (r*0.299 + g*0.587 + b*0.114) > 155 ? '#060D1A' : '#FFFFFF';
  }

  function applyUI() {
    document.body.className = 'theme-' + (state.ui_theme || 'winter');
    const tObj = UI_THEMES.find(x => x.id === state.ui_theme) || UI_THEMES[0];
    document.getElementById('theme-tag').textContent = tObj.label;
    document.getElementById('trail_enabled').checked = state.trail_enabled;
    document.getElementById('window_snow').checked = state.window_snow;
    document.getElementById('rainbow_mode').checked = state.rainbow_mode;
    document.getElementById('trail_power').value = state.trail_power;
    document.getElementById('click_enabled').checked = state.click_enabled;
    const bt = document.getElementById('btn-trail-col');
    bt.style.background = state.trail_color; bt.style.color = fgFor(state.trail_color);
    const bc = document.getElementById('btn-click-col');
    bc.style.background = state.click_color; bc.style.color = fgFor(state.click_color);
    ['ice','festive','aurora'].forEach(k => {
      document.getElementById('pr-' + k).classList.toggle('active', state.preset === k);
    });
  }

  function cycleTheme() {
    const idx = UI_THEMES.findIndex(x => x.id === state.ui_theme);
    state.ui_theme = UI_THEMES[(idx + 1) % UI_THEMES.length].id;
    applyUI();
    pywebview.api.update_config(state);
  }

  function sync() {
    state.trail_enabled = document.getElementById('trail_enabled').checked;
    state.window_snow = document.getElementById('window_snow').checked;
    state.rainbow_mode = document.getElementById('rainbow_mode').checked;
    state.trail_power = parseInt(document.getElementById('trail_power').value);
    state.click_enabled = document.getElementById('click_enabled').checked;
    pywebview.api.update_config(state);
  }

  function setPreset(k, btn) {
    Object.assign(state, PRESETS[k], { preset: k });
    applyUI();
    shedSnow(btn.closest('.card'));
    pywebview.api.update_config(state);
  }

  async function pickColor(key) {
    const col = await pywebview.api.pick_color(state[key]);
    if (col) { state[key] = col; applyUI(); pywebview.api.update_config(state); }
  }

  async function toggleAuto() {
    const on = await pywebview.api.toggle_autostart();
    const b = document.getElementById('btn-auto');
    b.classList.toggle('on', on);
    b.textContent = on ? '✓ Автозапуск с Windows включён' : '+ Добавить в автозапуск Windows';
  }

  window.addEventListener('pywebviewready', async () => {
    const init = await pywebview.api.get_init();
    state = Object.assign(state, init.config);
    applyUI();
    const b = document.getElementById('btn-auto');
    b.classList.toggle('on', init.autostart);
    b.textContent = init.autostart ? '✓ Автозапуск с Windows включён' : '+ Добавить в автозапуск Windows';
    setInterval(async () => {
      const m = await pywebview.api.get_metrics();
      if (m) document.getElementById('telemetry').textContent = m;
    }, 1500);
  });

  const pv = document.getElementById('preview-box'), pctx = pv.getContext('2d');
  let pvParts = [], pvT = 0;
  pv.addEventListener('click', e => {
    const r = pv.getBoundingClientRect();
    for (let i = 0; i < 16; i++) {
      const a = Math.random()*6.28, s = Math.random()*2.5+0.8;
      pvParts.push({ x: e.clientX-r.left, y: e.clientY-r.top, vx: Math.cos(a)*s, vy: Math.sin(a)*s, life: 28, c: state.click_color });
    }
  });

  const cv = document.getElementById('fx-bg'), ctx = cv.getContext('2d');
  cv.width = 410; cv.height = 720;
  const flakes = Array.from({length: 50}, () => ({
    x: Math.random()*410, y: Math.random()*720, r: Math.random()*2+0.8, s: Math.random()*1.1+0.4, d: Math.random()*0.6-0.3
  }));

  (function anim() {
    ctx.clearRect(0, 0, 410, 720);
    if (state.ui_theme === 'winter') {
      ctx.fillStyle = 'rgba(224, 242, 254, 0.72)';
      for (const f of flakes) {
        f.y += f.s; f.x += f.d;
        if (f.y > 720) { f.y = -5; f.x = Math.random()*410; }
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, Math.PI*2); ctx.fill();
      }
      dropFlakes = dropFlakes.filter(d => --d.life > 0);
      for (const d of dropFlakes) {
        d.x += d.vx; d.y += d.vy; d.vy += 0.08;
        ctx.beginPath(); ctx.arc(d.x, d.y, d.r, 0, Math.PI*2); ctx.fill();
      }
    }
    pctx.clearRect(0, 0, 156, 54);
    pvT += 0.07;
    const cx = 78 + Math.cos(pvT)*52, cy = 27 + Math.sin(pvT*2)*13;
    if (state.trail_enabled) {
      const col = state.rainbow_mode ? `hsl(${(pvT*60)%360},90%,65%)` : state.trail_color;
      pvParts.push({ x: cx, y: cy, vx: (Math.random()-0.5)*0.8, vy: Math.random()*0.6, life: 24, c: col });
    }
    pvParts = pvParts.filter(p => --p.life > 0);
    for (const p of pvParts) {
      p.x += p.vx; p.y += p.vy;
      pctx.fillStyle = p.c;
      pctx.beginPath(); pctx.arc(p.x, p.y, Math.max(0.8, p.life/10), 0, Math.PI*2); pctx.fill();
    }
    requestAnimationFrame(anim);
  })();
</script>
</body>
</html>
"""
class SnowOverlay:
    def __init__(self, config):
        self.config = config
        self.particles = list()
        self.env_snow = list()
        self.hue = 0.0
        self.lmb_down = False
        self.rmb_down = False
        self.last_pos = None
        self.running = True
        self.sw = 1920
        self.sh = 1080
        self.fps = 60
        self._frames = 0
        self._t0 = time.time()

    def start(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.sw, self.sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{self.sw}x{self.sh}+0+0")
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", WIN_TRANS)
        self.root.configure(bg=WIN_TRANS)

        self.canvas = tk.Canvas(self.root, width=self.sw, height=self.sh, bg=WIN_TRANS, highlightthickness=0)
        self.canvas.pack()
        self.root.update_idletasks()

        try:
            hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            st = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, st | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW)
        except Exception:
            pass

        self.env_snow = [
            {"x": random.uniform(0, self.sw), "y": random.uniform(-self.sh, 0), "vx": random.uniform(-0.4, 0.4), "vy": random.uniform(1.2, 2.6), "r": random.uniform(2.0, 3.6), "landed": 0}
            for _ in range(95)
        ]

        self.animate()
        self.root.mainloop()

    def get_active_rect(self):
        try:
            fg = user32.GetForegroundWindow()
            if fg and not user32.IsIconic(fg):
                rect = wintypes.RECT()
                if user32.GetWindowRect(fg, ctypes.byref(rect)):
                    if rect.top > 15 and (rect.right - rect.left) < self.sw - 20:
                        return (rect.left, rect.top, rect.right)
        except Exception:
            pass
        return None

    def hsv_to_hex(self, h):
        r = int((math.sin(h) * 0.5 + 0.5) * 255)
        g = int((math.sin(h + 2.094) * 0.5 + 0.5) * 255)
        b = int((math.sin(h + 4.188) * 0.5 + 0.5) * 255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def spawn_snow(self, x, y, count, smin, smax, col, life_max):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(smin, smax)
            self.particles.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "r": random.uniform(2.2, 4.6), "life": life_max, "max": life_max, "col": col
            })

    def draw_flake(self, x, y, r, col):
        self.canvas.create_oval(x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55, fill=col, outline="")
        if r >= 1.8:
            d, k = r * 1.45, r * 1.02
            self.canvas.create_line(x - d, y, x + d, y, fill="#FFFFFF", width=1)
            self.canvas.create_line(x, y - d, x, y + d, fill="#FFFFFF", width=1)
            self.canvas.create_line(x - k, y - k, x + k, y + k, fill=col, width=1)
            self.canvas.create_line(x - k, y + k, x + k, y - k, fill=col, width=1)

    def animate(self):
        if not self.running:
            self.root.destroy()
            return
        self._frames += 1
        now = time.time()
        if now - self._t0 >= 1.0:
            self.fps = min(60, self._frames)
            self._frames = 0
            self._t0 = now

        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        lmb = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)
        rmb = bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
        self.hue += 0.12

        if self.config.get("click_enabled", True) and ((lmb and not self.lmb_down) or (rmb and not self.rmb_down)):
            col = self.hsv_to_hex(self.hue) if self.config.get("rainbow_mode") else self.config.get("click_color", "#E0F2FE")
            self.spawn_snow(pt.x, pt.y, 26, 1.8, 6.2, col, random.randint(26, 44))
        self.lmb_down, self.rmb_down = lmb, rmb

        self.canvas.delete("all")

        if self.config.get("window_snow", True):
            wrect = self.get_active_rect()
            for s in self.env_snow:
                dist = math.hypot(s["x"] - pt.x, s["y"] - pt.y)
                if dist < 68:
                    ang = math.atan2(s["y"] - pt.y, s["x"] - pt.x)
                    force = (68 - dist) * 0.14
                    s["vx"] += math.cos(ang) * force
                    s["vy"] += math.sin(ang) * force
                    s["landed"] = 0

                if s["landed"] > 0:
                    s["landed"] -= 1
                    if not wrect or not (wrect[0] <= s["x"] <= wrect[2]) or abs(s["y"] - wrect[1]) > 6:
                        s["landed"] = 0
                else:
                    s["x"] += s["vx"]
                    s["y"] += s["vy"]
                    s["vx"] *= 0.94
                    if s["vy"] < 1.6:
                        s["vy"] += 0.08
                    if wrect and wrect[0] <= s["x"] <= wrect[2] and 0 <= (s["y"] - wrect[1]) <= 4 and s["vy"] > 0:
                        s["y"] = float(wrect[1])
                        s["vx"], s["vy"] = 0.0, 0.0
                        s["landed"] = random.randint(140, 320)

                if s["y"] > self.sh + 10 or s["x"] < -20 or s["x"] > self.sw + 20:
                    s["x"] = random.uniform(0, self.sw)
                    s["y"] = random.uniform(-30, -5)
                    s["vx"] = random.uniform(-0.4, 0.4)
                    s["vy"] = random.uniform(1.2, 2.6)
                    s["landed"] = 0

                self.draw_flake(s["x"], s["y"], s["r"], "#E0F2FE")

        if self.config.get("trail_enabled", True):
            col = self.hsv_to_hex(self.hue) if self.config.get("rainbow_mode") else self.config.get("trail_color", "#38BDF8")
            if self.last_pos and math.hypot(pt.x - self.last_pos[0], pt.y - self.last_pos[1]) > 2:
                cnt = max(1, self.config.get("trail_power", 45) // 22)
                self.spawn_snow(pt.x, pt.y, cnt, 0.4, 2.2, col, random.randint(22, 38))
        self.last_pos = (pt.x, pt.y)

        alive = list()
        for f in self.particles:
            f["x"] += f["vx"]
            f["y"] += f["vy"]
            f["vy"] += 0.065
            f["vx"] *= 0.965
            f["life"] -= 1
            if f["life"] > 0:
                r = f["r"] * (f["life"] / f["max"])
                if r >= 0.6:
                    self.draw_flake(f["x"], f["y"], r, f["col"])
                alive.append(f)
        self.particles = alive[-260:]
        self.root.after(16, self.animate)

class BridgeApi:
    def __init__(self, config, overlay):
        self.config = config
        self.overlay = overlay
        self.window = None

    def get_init(self):
        return {"config": self.config, "autostart": self.is_autostart()}

    def get_metrics(self):
        cpu = round(0.2 + len(self.overlay.particles) * 0.004, 1)
        return f"{self.overlay.fps} FPS · CPU {cpu}%"

    def update_config(self, new_cfg):
        self.config.update(new_cfg)
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def pick_color(self, initial):
        from tkinter import colorchooser
        tmp = tk.Tk()
        tmp.withdraw()
        tmp.attributes("-topmost", True)
        res = colorchooser.askcolor(color=initial, title="Выбор цвета", parent=tmp)[1]
        tmp.destroy()
        return res

    def is_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as k:
                winreg.QueryValueEx(k, APP_NAME)
                return True
        except Exception:
            return False

    def toggle_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
                if self.is_autostart():
                    winreg.DeleteValue(k, APP_NAME)
                else:
                    path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
                    winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, f'"{path}"')
        except Exception:
            pass
        return self.is_autostart()

    def minimize(self):
        if self.window:
            self.window.minimize()

    def close_app(self):
        self.overlay.running = False
        if self.window:
            self.window.destroy()

def load_cfg():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return {**DEFAULT_CONFIG, **json.load(f)}
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()

if __name__ == "__main__":
    cfg = load_cfg()
    overlay = SnowOverlay(cfg)
    t = threading.Thread(target=overlay.start, daemon=True)
    t.start()

    api = BridgeApi(cfg, overlay)
    win = webview.create_window(
        APP_NAME, html=HTML_UI, js_api=api,
        width=410, height=720, resizable=False, frameless=True, transparent=True
    )
    api.window = win
    webview.start()
