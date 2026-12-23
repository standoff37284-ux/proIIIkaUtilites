import tkinter as tk
from tkinter import colorchooser
import ctypes
from ctypes import wintypes
import math
import json
import os
import sys
import winreg
import random

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02

APP_NAME = "proIIIkaUtilites"
CONFIG_FILE = "proIIIka_config.json"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
WIN_TRANS = "#010101"

THEMES = {
    "Wave": {
        "title": "Моя волна", "desc": "Тёмная основа с живым неоновым сиянием",
        "bg": "#0A0F14", "card": "#121A22", "glass": "#17222D",
        "border": "#233342", "accent": "#FFCC00", "glow1": "#0D5C6B", "glow2": "#3B1E6E",
        "text": "#F4F7F9", "muted": "#7D92A1", "live": "wave"
    },
    "Claude": {
        "title": "Claude Minimal", "desc": "Тёплый графит, терракота и мягкое свечение",
        "bg": "#1B1A17", "card": "#252420", "glass": "#2E2C27",
        "border": "#3D3A33", "accent": "#D97757", "glow1": "#593224", "glow2": "#3A2C23",
        "text": "#ECEBE4", "muted": "#96938A", "live": "wave"
    },
    "NewYear": {
        "title": "Зимняя ночь", "desc": "Глубокий синий с тихим снегопадом",
        "bg": "#08111E", "card": "#0F1E33", "glass": "#152842",
        "border": "#223D63", "accent": "#38BDF8", "glow1": "#113A5E", "glow2": "#1D2B53",
        "text": "#F0F9FF", "muted": "#7FA6C9", "live": "snow"
    },
    "Mono": {
        "title": "Монохром", "desc": "Строгий чёрно-белый с живым пульсом",
        "bg": "#09090B", "card": "#131316", "glass": "#1B1B20",
        "border": "#2E2E36", "accent": "#FFFFFF", "glow1": "#27272A", "glow2": "#18181B",
        "text": "#FAFAFA", "muted": "#8E8E9A", "live": "pulse"
    }
}

DEFAULT_CONFIG = {
    "user_name": "proIIIka", "theme": "Wave", "custom_accent": "",
    "trail_enabled": True, "snow_particles": True, "trail_length": 35,
    "trail_color": "#38BDF8", "rainbow_mode": False, "click_enabled": True, "click_color": "#FFCC00"
}

def round_poly(canvas, x1, y1, x2, y2, r=24, **kw):
    pts = [
        x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2,
        x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1
    ]
    return canvas.create_polygon(pts, smooth=True, **kw)

def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"
class PillButton(tk.Canvas):
    def __init__(self, parent, text, bg_p, fill, fg, cmd, w=140, h=36, r=18, font=("Segoe UI", 9, "bold"), outline=""):
        super().__init__(parent, width=w, height=h, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.cmd, self.fill, self.text, self.fg, self.r, self.font, self.outline = cmd, fill, text, fg, r, font, outline
        self.w, self.h = w, h
        self.render()
        self.bind("<Button-1>", lambda e: self.cmd())

    def render(self):
        self.delete("all")
        round_poly(self, 1, 1, self.w - 1, self.h - 1, r=self.r, fill=self.fill, outline=self.outline, width=1)
        self.create_text(self.w // 2, self.h // 2, text=self.text, fill=self.fg, font=self.font)

    def set_props(self, text=None, fill=None, fg=None):
        if text is not None: self.text = text
        if fill is not None: self.fill = fill
        if fg is not None: self.fg = fg
        self.render()

class ModernSwitch(tk.Canvas):
    def __init__(self, parent, bg_p, track_off, accent, state, cmd):
        super().__init__(parent, width=44, height=24, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.track_off, self.accent, self.state, self.cmd = track_off, accent, state, cmd
        self.render()
        self.bind("<Button-1>", self.toggle)

    def toggle(self, _=None):
        self.state = not self.state
        self.render()
        self.cmd(self.state)

    def render(self):
        self.delete("all")
        bg = self.accent if self.state else self.track_off
        round_poly(self, 1, 1, 43, 23, r=12, fill=bg, outline="")
        cx = 32 if self.state else 12
        knob = "#0A0F14" if (self.state and self.accent.upper() in ("#FFFFFF", "#FFCC00")) else "#FFFFFF"
        self.create_oval(cx - 8, 4, cx + 8, 20, fill=knob, outline="")

class ModernSlider(tk.Canvas):
    def __init__(self, parent, bg_p, track_bg, accent, val, vmin, vmax, cmd, w=324):
        super().__init__(parent, width=w, height=24, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.track_bg, self.accent, self.val, self.vmin, self.vmax, self.cmd, self.w = track_bg, accent, val, vmin, vmax, cmd, w
        self.render()
        self.bind("<Button-1>", self.drag)
        self.bind("<B1-Motion>", self.drag)

    def drag(self, e):
        ratio = max(0.0, min(1.0, (e.x - 10) / (self.w - 20)))
        self.val = int(self.vmin + ratio * (self.vmax - self.vmin))
        self.render()
        self.cmd(self.val)

    def render(self):
        self.delete("all")
        ratio = (self.val - self.vmin) / max(1, (self.vmax - self.vmin))
        x_pos = 10 + ratio * (self.w - 20)
        round_poly(self, 8, 9, self.w - 8, 15, r=3, fill=self.track_bg, outline="")
        if x_pos > 11:
            round_poly(self, 8, 9, x_pos, 15, r=3, fill=self.accent, outline="")
        self.create_oval(x_pos - 7, 5, x_pos + 7, 19, fill="#FFFFFF", outline=self.accent, width=2)
class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.points, self.particles, self.hue, self.phase = [], [], 0.0, 0.0
        self.lmb_down, self.rmb_down, self.tab, self.last_pos = False, False, "main", None
        self.drag_x, self.drag_y = 0, 0
        self.card_items = []

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.overrideredirect(True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.W, self.H = 400, 650
        self.root.geometry(f"{self.W}x{self.H}+{(sw-self.W)//2}+{(sh-self.H)//2}")
        self.root.attributes("-transparentcolor", WIN_TRANS)
        self.root.configure(bg=WIN_TRANS)

        self.ui_canvas = tk.Canvas(self.root, width=self.W, height=self.H, bg=WIN_TRANS, highlightthickness=0)
        self.ui_canvas.pack()

        self.snowflakes = [
            {"x": random.randint(20, self.W-20), "y": random.randint(20, self.H-20), "r": random.uniform(1.2, 2.8), "s": random.uniform(0.7, 1.8), "dx": random.uniform(-0.3, 0.3)}
            for _ in range(36)
        ]

        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        self.overlay.geometry(f"{sw}x{sh}+0+0")
        self.overlay.attributes("-topmost", True)
        self.overlay.attributes("-transparentcolor", WIN_TRANS)
        self.overlay.configure(bg=WIN_TRANS)

        self.canvas = tk.Canvas(self.overlay, width=sw, height=sh, bg=WIN_TRANS, highlightthickness=0)
        self.canvas.pack()
        self.overlay.update_idletasks()
        self.make_click_through(self.overlay)

        self.build_ui()
        self.animate()

    def make_click_through(self, win):
        try:
            hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
            st = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, st | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW)
        except Exception:
            pass

    def start_drag(self, e):
        self.drag_x, self.drag_y = e.x, e.y

    def do_drag(self, e):
        x = self.root.winfo_x() + e.x - self.drag_x
        y = self.root.winfo_y() + e.y - self.drag_y
        self.root.geometry(f"+{x}+{y}")

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return {**DEFAULT_CONFIG, **json.load(f)}
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def get_palette(self):
        t = THEMES.get(self.config.get("theme", "Wave"), THEMES["Wave"]).copy()
        if self.config.get("custom_accent"):
            t["accent"] = self.config["custom_accent"]
        return t

    def get_fg(self, hex_col):
        c = hex_col.lstrip("#")
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return "#0A0F14" if (r * 0.299 + g * 0.587 + b * 0.114) > 155 else "#FFFFFF"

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
        self.refresh_autostart()

    def refresh_autostart(self):
        p = self.get_palette()
        if self.is_autostart():
            self.auto_btn.set_props(text="✓ В автозапуске Windows", fill=p["accent"], fg=self.get_fg(p["accent"]))
        else:
            self.auto_btn.set_props(text="+ Добавить в автозапуск", fill=p["glass"], fg=p["text"])

    def add_glass_card(self, y, h, p, is_hero=False):
        poly = round_poly(self.ui_canvas, 22, y, self.W - 22, y + h, r=24, fill=p["card"], outline=p["border"], width=1)
        if is_hero:
            self.card_items.append(poly)
        frm = tk.Frame(self.ui_canvas, bg=p["card"])
        self.ui_canvas.create_window(self.W // 2, y + h // 2, window=frm, width=self.W - 68, height=h - 16)
        return frm
    def build_ui(self):
        for w in self.ui_canvas.winfo_children():
            w.destroy()
        self.ui_canvas.delete("all")
        self.card_items = []
        p = self.get_palette()
        accent_fg = self.get_fg(p["accent"])

        round_poly(self.ui_canvas, 2, 2, self.W - 2, self.H - 2, r=32, fill=p["bg"], outline=p["border"], width=1)

        top = tk.Frame(self.ui_canvas, bg=p["bg"])
        self.ui_canvas.create_window(self.W // 2, 34, window=top, width=self.W - 48, height=36)
        top.bind("<Button-1>", self.start_drag)
        top.bind("<B1-Motion>", self.do_drag)

        title_lbl = tk.Label(top, text="✳ proIIIkaUtilites", font=("Georgia", 14, "bold"), fg=p["text"], bg=p["bg"])
        title_lbl.pack(side="left")
        title_lbl.bind("<Button-1>", self.start_drag)
        title_lbl.bind("<B1-Motion>", self.do_drag)

        close_b = tk.Label(top, text="✕", font=("Segoe UI", 11, "bold"), fg=p["muted"], bg=p["bg"], cursor="hand2", padx=8)
        close_b.pack(side="right")
        close_b.bind("<Button-1>", lambda e: self.on_close())

        min_b = tk.Label(top, text="—", font=("Segoe UI", 11, "bold"), fg=p["muted"], bg=p["bg"], cursor="hand2", padx=8)
        min_b.pack(side="right")
        min_b.bind("<Button-1>", lambda e: self.minimize_win())

        nav = tk.Frame(self.ui_canvas, bg=p["bg"])
        self.ui_canvas.create_window(self.W // 2, 82, window=nav, width=self.W - 44, height=38)
        PillButton(nav, "Настройки", p["bg"], p["accent"] if self.tab == "main" else p["card"], accent_fg if self.tab == "main" else p["muted"], lambda: self.set_tab("main"), w=172, h=36, r=18).pack(side="left")
        PillButton(nav, "Темы оформления", p["bg"], p["accent"] if self.tab == "themes" else p["card"], accent_fg if self.tab == "themes" else p["muted"], lambda: self.set_tab("themes"), w=172, h=36, r=18).pack(side="right")

        if self.tab == "themes":
            y_pos = 122
            for k, info in THEMES.items():
                c = self.add_glass_card(y_pos, 84, p)
                box = tk.Frame(c, bg=p["card"])
                box.pack(side="left", fill="both", expand=True, pady=6)
                tk.Label(box, text=info["title"], font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"]).pack(anchor="w")
                tk.Label(box, text=info["desc"], font=("Segoe UI", 8), fg=p["muted"], bg=p["card"]).pack(anchor="w", pady=(2, 0))
                active = (self.config.get("theme") == k and not self.config.get("custom_accent"))
                PillButton(c, "Активна" if active else "Выбрать", p["card"], p["accent"] if active else p["glass"], accent_fg if active else p["text"], lambda name=k: self.apply_theme(name), w=84, h=32, r=16).pack(side="right")
                y_pos += 96
            p_btn = tk.Frame(self.ui_canvas, bg=p["bg"])
            self.ui_canvas.create_window(self.W // 2, y_pos + 24, window=p_btn, width=self.W - 44, height=40)
            PillButton(p_btn, "Выбрать свой акцентный цвет", p["bg"], p["glass"], p["text"], self.pick_accent, w=self.W - 44, h=38, r=19, outline=p["border"]).pack()
            return

        hero = self.add_glass_card(118, 118, p, is_hero=True)
        self.name_lbl = tk.Label(hero, text=self.config["user_name"], font=("Georgia", 22, "bold"), fg=p["text"], bg=p["card"])
        self.name_lbl.pack(pady=(6, 10))
        row = tk.Frame(hero, bg=p["card"])
        row.pack()
        self.name_in = tk.Entry(row, font=("Segoe UI", 9), bg=p["glass"], fg=p["text"], insertbackground=p["accent"], relief="flat", width=18, justify="center")
        self.name_in.insert(0, self.config["user_name"])
        self.name_in.pack(side="left", ipady=5, padx=(0, 8))
        PillButton(row, "Сохранить", p["card"], p["accent"], accent_fg, self.save_name, w=92, h=30, r=15).pack(side="left")

        c1 = self.add_glass_card(250, 206, p)
        r1 = tk.Frame(c1, bg=p["card"])
        r1.pack(fill="x", pady=(4, 6))
        tk.Label(r1, text="Эффекты курсора", font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"]).pack(side="left")
        ModernSwitch(r1, p["card"], p["glass"], p["accent"], self.config["trail_enabled"], lambda v: self.set_cfg("trail_enabled", v)).pack(side="right")

        r2 = tk.Frame(c1, bg=p["card"])
        r2.pack(fill="x", pady=4)
        tk.Label(r2, text="Физика снежинок", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(side="left")
        ModernSwitch(r2, p["card"], p["glass"], p["accent"], self.config.get("snow_particles", True), lambda v: self.set_cfg("snow_particles", v)).pack(side="right")

        r3 = tk.Frame(c1, bg=p["card"])
        r3.pack(fill="x", pady=4)
        tk.Label(r3, text="RGB перелив", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(side="left")
        ModernSwitch(r3, p["card"], p["glass"], p["accent"], self.config["rainbow_mode"], lambda v: self.set_cfg("rainbow_mode", v)).pack(side="right")

        tk.Label(c1, text="Интенсивность следа", font=("Segoe UI", 8), fg=p["muted"], bg=p["card"]).pack(anchor="w", pady=(4, 0))
        ModernSlider(c1, p["card"], p["glass"], p["accent"], self.config["trail_length"], 10, 80, lambda v: self.set_cfg("trail_length", v), w=328).pack()

        self.t_col_btn = PillButton(c1, "Цвет частиц / шлейфа", p["card"], self.config["trail_color"], self.get_fg(self.config["trail_color"]), self.pick_trail_col, w=328, h=30, r=15)
        self.t_col_btn.pack(pady=(6, 0))

        c2 = self.add_glass_card(470, 96, p)
        r4 = tk.Frame(c2, bg=p["card"])
        r4.pack(fill="x", pady=(4, 8))
        tk.Label(r4, text="Взрыв снежинок при клике", font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"]).pack(side="left")
        ModernSwitch(r4, p["card"], p["glass"], p["accent"], self.config["click_enabled"], lambda v: self.set_cfg("click_enabled", v)).pack(side="right")
        self.c_col_btn = PillButton(c2, "Цвет взрыва при клике", p["card"], self.config["click_color"], self.get_fg(self.config["click_color"]), self.pick_click_col, w=328, h=30, r=15)
        self.c_col_btn.pack()

        bot = tk.Frame(self.ui_canvas, bg=p["bg"])
        self.ui_canvas.create_window(self.W // 2, 605, window=bot, width=self.W - 44, height=40)
        self.auto_btn = PillButton(bot, "", p["bg"], p["glass"], p["text"], self.toggle_autostart, w=self.W - 44, h=38, r=19, outline=p["border"])
        self.auto_btn.pack()
        self.refresh_autostart()

    def minimize_win(self):
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind("<Map>", self.restore_win)

    def restore_win(self, _=None):
        if self.root.state() == "normal":
            self.root.overrideredirect(True)
            self.root.unbind("<Map>")

    def set_tab(self, t):
        self.tab = t
        self.build_ui()

    def apply_theme(self, name):
        self.config["theme"], self.config["custom_accent"] = name, ""
        self.save_config()
        self.build_ui()

    def pick_accent(self):
        c = colorchooser.askcolor(title="Акцентный цвет")[1]
        if c:
            self.config["custom_accent"] = c
            self.save_config()
            self.build_ui()

    def save_name(self):
        val = self.name_in.get().strip()
        if val:
            self.config["user_name"] = val
            self.name_lbl.config(text=val)
            self.save_config()

    def set_cfg(self, k, v):
        self.config[k] = v
        self.save_config()

    def pick_trail_col(self):
        c = colorchooser.askcolor(title="Цвет частиц")[1]
        if c:
            self.set_cfg("trail_color", c)
            self.t_col_btn.set_props(fill=c, fg=self.get_fg(c))

    def pick_click_col(self):
        c = colorchooser.askcolor(title="Цвет взрыва")[1]
        if c:
            self.set_cfg("click_color", c)
            self.c_col_btn.set_props(fill=c, fg=self.get_fg(c))

    def hsv_to_hex(self, h):
        r, g, b = int((math.sin(h)*0.5+0.5)*255), int((math.sin(h+2.094)*0.5+0.5)*255), int((math.sin(h+4.188)*0.5+0.5)*255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def spawn_burst(self, x, y, cnt, smin, smax, col, lmax):
        for _ in range(cnt):
            a, s = random.uniform(0, math.pi * 2), random.uniform(smin, smax)
            self.particles.append({"x": float(x), "y": float(y), "vx": math.cos(a)*s, "vy": math.sin(a)*s, "r": random.uniform(2.0, 4.2), "life": lmax, "max": lmax, "col": col})

    def update_bg_fx(self):
        p = self.get_palette()
        live = p.get("live")
        self.ui_canvas.delete("wave_fx")
        if live == "wave":
            self.phase += 0.04
            cx = self.W // 2 + math.sin(self.phase) * 70
            cy = 240 + math.cos(self.phase * 0.7) * 60
            glow = lerp_hex(p["glow1"], p["glow2"], math.sin(self.phase * 0.5) * 0.5 + 0.5)
            for i in range(6, 0, -1):
                rad = i * 32
                col = lerp_hex(p["bg"], glow, (7 - i) / 7)
                self.ui_canvas.create_oval(cx - rad, cy - rad, cx + rad, cy + rad, fill=col, outline="", tags="wave_fx")
            self.ui_canvas.tag_lower("wave_fx")
            self.ui_canvas.tag_lower(self.ui_canvas.find_all()[0])
        elif live == "snow":
            for s in self.snowflakes:
                s["y"], s["x"] = s["y"] + s["s"], s["x"] + s["dx"]
                if s["y"] > self.H - 10: s["y"], s["x"] = 10, random.randint(20, self.W - 20)
                self.ui_canvas.create_oval(s["x"]-s["r"], s["y"]-s["r"], s["x"]+s["r"], s["y"]+s["r"], fill="#E0F2FE", outline="", tags="wave_fx")
            self.ui_canvas.tag_lower("wave_fx")
            self.ui_canvas.tag_lower(self.ui_canvas.find_all()[0])
        elif live == "pulse" and self.card_items:
            self.phase += 0.08
            v = int(80 + (math.sin(self.phase) * 0.5 + 0.5) * 175)
            self.ui_canvas.itemconfig(self.card_items[0], outline=f"#{v:02x}{v:02x}{v:02x}")

                    def animate(self):
            pt = wintypes.POINT()
            user32.GetCursorPos(ctypes.byref(pt))
            lmb, rmb = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000), bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
            self.hue += 0.12
            if self.config["click_enabled"] and ((lmb and not self.lmb_down) or (rmb and not self.rmb_down)):
                    col = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["click_color"]
                    self.spawn_burst(pt.x, pt.y, 24, 1.8, 6.0, col, random.randint(24, 40))
            self.lmb_down, self.rmb_down = lmb, rmb
            self.canvas.delete("all")
            if self.config["trail_enabled"]:
                    col = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["trail_color"]



            if self.config.get("snow_particles", True):
                if self.last_pos and math.hypot(pt.x - self.last_pos[0], pt.y - self.last_pos[1]) > 2:
                    self.spawn_burst(pt.x, pt.y, max(1, self.config["trail_length"] // 22), 0.4, 2.0, col, random.randint(20, 35))
            else:
                self.points.append((pt.x, pt.y))
                self.points = self.points[-self.config["trail_length"]:]
                for i in range(1, len(self.points)):
                    w = max(1, int(6 * (i / len(self.points))))
                    c_seg = self.hsv_to_hex(self.hue - (len(self.points) - i) * 0.15) if self.config["rainbow_mode"] else col
                    self.canvas.create_line(self.points[i-1][0], self.points[i-1][1], self.points[i][0], self.points[i][1], fill=c_seg, width=w, capstyle=tk.ROUND)
        else:
            self.points.clear()
        self.last_pos = (pt.x, pt.y)

        alive = []
        for f in self.particles:
            f["x"] += f["vx"]
            f["y"] += f["vy"]
            f["vy"] += 0.07
            f["vx"] *= 0.96
            f["life"] -= 1
            if f["life"] > 0:
                r = f["r"] * (f["life"] / f["max"])
                if r >= 0.6:
                    px, py = f["x"], f["y"]
                    self.canvas.create_oval(px - r, py - r, px + r, py + r, fill=f["col"], outline="")
                    if r > 2.2:
                        self.canvas.create_line(px - r*1.4, py, px + r*1.4, py, fill="#FFFFFF", width=1)
                        self.canvas.create_line(px, py - r*1.4, px, py + r*1.4, fill="#FFFFFF", width=1)
                alive.append(f)
        self.particles = alive[-250:]

        self.update_bg_fx()
        self.root.after(16, self.animate)

    def on_close(self):
        self.save_config()
        self.overlay.destroy()
        self.root.destroy()

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
