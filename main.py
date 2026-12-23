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

PAL = {
    "bg_top": "#060D1A",
    "bg_bot": "#0D1F3C",
    "aurora": "#123C69",
    "glass": "#11223D",
    "glass_hi": "#183054",
    "border": "#2B5288",
    "accent": "#38BDF8",
    "gold": "#FBBF24",
    "text": "#F0F9FF",
    "muted": "#8CB4D9",
    "snow_cap": "#E0F2FE"
}

PRESETS = {
    "ice": {"label": "❄️ Ледяной", "trail": "#38BDF8", "click": "#E0F2FE", "rainbow": False, "power": 42},
    "festive": {"label": "🎄 Праздник", "trail": "#FBBF24", "click": "#EF4444", "rainbow": False, "power": 55},
    "aurora": {"label": "✨ Сияние", "trail": "#34D399", "click": "#A78BFA", "rainbow": True, "power": 50}
}

DEFAULT_CONFIG = {
    "preset": "ice",
    "trail_enabled": True,
    "trail_power": 42,
    "trail_color": "#38BDF8",
    "rainbow_mode": False,
    "click_enabled": True,
    "click_color": "#E0F2FE"
}

def round_poly(canvas, x1, y1, x2, y2, r=26, **kw):
    pts = (
        x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2,
        x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1
    )
    return canvas.create_polygon(pts, smooth=True, **kw)

def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"

class GlassPill(tk.Canvas):
    def __init__(self, parent, text, bg_p, fill, fg, cmd, w=110, h=34, r=17, outline=""):
        super().__init__(parent, width=w, height=h, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.cmd, self.fill, self.text, self.fg, self.r, self.outline, self.w, self.h = cmd, fill, text, fg, r, outline, w, h
        self.render()
        self.bind("<Button-1>", lambda e: self.cmd())

    def render(self):
        self.delete("all")
        round_poly(self, 1, 1, self.w - 1, self.h - 1, r=self.r, fill=self.fill, outline=self.outline, width=1)
        self.create_text(self.w // 2, self.h // 2, text=self.text, fill=self.fg, font=("Segoe UI", 9, "bold"))

    def set_props(self, text=None, fill=None, fg=None, outline=None):
        if text is not None: self.text = text
        if fill is not None: self.fill = fill
        if fg is not None: self.fg = fg
        if outline is not None: self.outline = outline
        self.render()

class IceSwitch(tk.Canvas):
    def __init__(self, parent, bg_p, state, cmd):
        super().__init__(parent, width=46, height=24, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.state, self.cmd = state, cmd
        self.render()
        self.bind("<Button-1>", self.toggle)

    def toggle(self, _=None):
        self.state = not self.state
        self.render()
        self.cmd(self.state)

    def set_state(self, val):
        self.state = val
        self.render()

    def render(self):
        self.delete("all")
        bg = PAL["accent"] if self.state else PAL["glass_hi"]
        round_poly(self, 1, 1, 45, 23, r=12, fill=bg, outline=PAL["border"], width=1)
        cx = 33 if self.state else 13
        knob = "#060D1A" if self.state else PAL["muted"]
        self.create_oval(cx - 7, 5, cx + 7, 19, fill=knob, outline="")
class IceSlider(tk.Canvas):
    def __init__(self, parent, bg_p, val, vmin, vmax, cmd, w=326):
        super().__init__(parent, width=w, height=24, bg=bg_p, highlightthickness=0, cursor="hand2")
        self.val, self.vmin, self.vmax, self.cmd, self.w = val, vmin, vmax, cmd, w
        self.render()
        self.bind("<Button-1>", self.drag)
        self.bind("<B1-Motion>", self.drag)

    def drag(self, e):
        ratio = max(0.0, min(1.0, (e.x - 10) / (self.w - 20)))
        self.val = int(self.vmin + ratio * (self.vmax - self.vmin))
        self.render()
        self.cmd(self.val)

    def set_val(self, v):
        self.val = v
        self.render()

    def render(self):
        self.delete("all")
        ratio = (self.val - self.vmin) / max(1, (self.vmax - self.vmin))
        x_pos = 10 + ratio * (self.w - 20)
        round_poly(self, 8, 9, self.w - 8, 15, r=3, fill=PAL["glass_hi"], outline="")
        if x_pos > 11:
            round_poly(self, 8, 9, x_pos, 15, r=3, fill=PAL["accent"], outline="")
        self.create_oval(x_pos - 7, 5, x_pos + 7, 19, fill="#FFFFFF", outline=PAL["accent"], width=2)

class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.particles = list()
        self.hue, self.phase = 0.0, 0.0
        self.lmb_down, self.rmb_down, self.last_pos = False, False, None
        self.drag_x, self.drag_y = 0, 0
        self.preset_btns = {}

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.overrideredirect(True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.W, self.H = 406, 680
        self.root.geometry(f"{self.W}x{self.H}+{(sw-self.W)//2}+{(sh-self.H)//2}")
        self.root.attributes("-transparentcolor", WIN_TRANS)
        self.root.configure(bg=WIN_TRANS)

        self.ui = tk.Canvas(self.root, width=self.W, height=self.H, bg=WIN_TRANS, highlightthickness=0)
        self.ui.pack()

        self.bg_snow = [
            {"x": random.randint(18, self.W - 18), "y": random.randint(18, self.H - 18), "r": random.uniform(1.2, 3.0), "s": random.uniform(0.6, 1.7), "dx": random.uniform(-0.35, 0.35)}
            for _ in range(48)
        ]
        self.stars = [
            (random.randint(30, self.W - 30), random.randint(25, 220), random.uniform(0, 6.28))
            for _ in range(18)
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
        self.root.geometry(f"+{self.root.winfo_x() + e.x - self.drag_x}+{self.root.winfo_y() + e.y - self.drag_y}")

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

    def get_fg(self, hex_col):
        c = hex_col.lstrip("#")
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return "#060D1A" if (r * 0.299 + g * 0.587 + b * 0.114) > 155 else "#FFFFFF"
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
        if self.is_autostart():
            self.auto_btn.set_props(text="✓ Автозапуск с Windows включён", fill=PAL["accent"], fg="#060D1A", outline=PAL["accent"])
        else:
            self.auto_btn.set_props(text="+ Добавить в автозапуск Windows", fill=PAL["glass"], fg=PAL["text"], outline=PAL["border"])

    def draw_snow_cap(self, x1, y, x2):
        pts = (
            x1 + 24, y,
            x2 - 24, y,
            x2 - 14, y + 3,
            x2 - 28, y + 7,
            x2 - 65, y + 4,
            (x1 + x2) // 2 + 12, y + 9,
            (x1 + x2) // 2 - 28, y + 4,
            x1 + 68, y + 8,
            x1 + 26, y + 5,
            x1 + 14, y + 3
        )
        self.ui.create_polygon(pts, smooth=True, fill=PAL["snow_cap"], outline="")

    def add_glass_card(self, y, h, snow_cap=True):
        x1, x2 = 22, self.W - 22
        round_poly(self.ui, x1, y + 2, x2, y + h + 2, r=26, fill="#040914", outline="")
        round_poly(self.ui, x1, y, x2, y + h, r=26, fill=PAL["glass"], outline=PAL["border"], width=1)
        if snow_cap:
            self.draw_snow_cap(x1, y, x2)
        frm = tk.Frame(self.ui, bg=PAL["glass"])
        self.ui.create_window(self.W // 2, y + h // 2 + 2, window=frm, width=self.W - 68, height=h - 18)
        return frm

    def build_ui(self):
        for w in self.ui.winfo_children():
            w.destroy()
        self.ui.delete("all")

        round_poly(self.ui, 2, 2, self.W - 2, self.H - 2, r=34, fill=PAL["bg_bot"], outline=PAL["border"], width=2)
        round_poly(self.ui, 4, 4, self.W - 4, 340, r=32, fill=PAL["bg_top"], outline="")
        round_poly(self.ui, 28, 36, self.W - 28, 210, r=60, fill=PAL["aurora"], outline="")

        top = tk.Frame(self.ui, bg=PAL["bg_top"])
        self.ui.create_window(self.W // 2, 32, window=top, width=self.W - 48, height=34)
        top.bind("<Button-1>", self.start_drag)
        top.bind("<B1-Motion>", self.do_drag)

        lbl_app = tk.Label(top, text="❄️ proIIIkaUtilites", font=("Segoe UI", 12, "bold"), fg=PAL["text"], bg=PAL["bg_top"])
        lbl_app.pack(side="left")
        lbl_app.bind("<Button-1>", self.start_drag)
        lbl_app.bind("<B1-Motion>", self.do_drag)

        close_b = tk.Label(top, text="✕", font=("Segoe UI", 11, "bold"), fg=PAL["muted"], bg=PAL["bg_top"], cursor="hand2", padx=8)
        close_b.pack(side="right")
        close_b.bind("<Button-1>", lambda e: self.on_close())

        min_b = tk.Label(top, text="—", font=("Segoe UI", 11, "bold"), fg=PAL["muted"], bg=PAL["bg_top"], cursor="hand2", padx=8)
        min_b.pack(side="right")
        min_b.bind("<Button-1>", lambda e: self.minimize_win())

        hero = self.add_glass_card(66, 94, snow_cap=True)
        tk.Label(hero, text="NEW YEAR GLASS EDITION", font=("Segoe UI", 8, "bold"), fg=PAL["gold"], bg=PAL["glass"]).pack(pady=(4, 0))
        tk.Label(hero, text="proIIIka", font=("Segoe UI", 22, "bold"), fg=PAL["text"], bg=PAL["glass"]).pack(pady=(0, 2))

        p_card = self.add_glass_card(174, 86, snow_cap=True)
        tk.Label(p_card, text="Быстрые пресеты эффектов", font=("Segoe UI", 9, "bold"), fg=PAL["muted"], bg=PAL["glass"]).pack(anchor="w", pady=(2, 6))
        p_row = tk.Frame(p_card, bg=PAL["glass"])
        p_row.pack(fill="x")
        self.preset_btns = {}
        for idx, (pkey, pinfo) in enumerate(PRESETS.items()):
            active = (self.config.get("preset") == pkey)
            btn = GlassPill(
                p_row, pinfo["label"], PAL["glass"],
                PAL["accent"] if active else PAL["glass_hi"],
                "#060D1A" if active else PAL["text"],
                lambda k=pkey: self.apply_preset(k), w=104, h=32, r=16,
                outline=PAL["accent"] if active else PAL["border"]
            )
            btn.pack(side="left", padx=(0 if idx == 0 else 6, 0))
            self.preset_btns[pkey] = btn

        c1 = self.add_glass_card(274, 186, snow_cap=True)
        r1 = tk.Frame(c1, bg=PAL["glass"])
        r1.pack(fill="x", pady=(4, 6))
        tk.Label(r1, text="Снежный шлейф курсора", font=("Segoe UI", 10, "bold"), fg=PAL["text"], bg=PAL["glass"]).pack(side="left")
        self.sw_trail = IceSwitch(r1, PAL["glass"], self.config["trail_enabled"], lambda v: self.set_cfg("trail_enabled", v))
        self.sw_trail.pack(side="right")

        r2 = tk.Frame(c1, bg=PAL["glass"])
        r2.pack(fill="x", pady=4)
        tk.Label(r2, text="Новогодний RGB-перелив", font=("Segoe UI", 9), fg=PAL["muted"], bg=PAL["glass"]).pack(side="left")
        self.sw_rgb = IceSwitch(r2, PAL["glass"], self.config["rainbow_mode"], lambda v: self.set_cfg("rainbow_mode", v))
        self.sw_rgb.pack(side="right")

        tk.Label(c1, text="Интенсивность и густота снежинок", font=("Segoe UI", 8), fg=PAL["muted"], bg=PAL["glass"]).pack(anchor="w", pady=(4, 0))
        self.sl_power = IceSlider(c1, PAL["glass"], self.config["trail_power"], 15, 85, lambda v: self.set_cfg("trail_power", v), w=332)
        self.sl_power.pack()

        self.t_col_btn = GlassPill(c1, "Цвет снежинок курсора", PAL["glass"], self.config["trail_color"], self.get_fg(self.config["trail_color"]), self.pick_trail_col, w=332, h=30, r=15)
        self.t_col_btn.pack(pady=(6, 0))

        c2 = self.add_glass_card(474, 96, snow_cap=True)
        r3 = tk.Frame(c2, bg=PAL["glass"])
        r3.pack(fill="x", pady=(4, 8))
        tk.Label(r3, text="Салют из снежинок при клике", font=("Segoe UI", 10, "bold"), fg=PAL["text"], bg=PAL["glass"]).pack(side="left")
        self.sw_click = IceSwitch(r3, PAL["glass"], self.config["click_enabled"], lambda v: self.set_cfg("click_enabled", v))
        self.sw_click.pack(side="right")

        self.c_col_btn = GlassPill(c2, "Цвет салюта при клике", PAL["glass"], self.config["click_color"], self.get_fg(self.config["click_color"]), self.pick_click_col, w=332, h=30, r=15)
        self.c_col_btn.pack()

        bot = tk.Frame(self.ui, bg=PAL["bg_bot"])
        self.ui.create_window(self.W // 2, 622, window=bot, width=self.W - 44, height=78)
        self.auto_btn = GlassPill(bot, "", PAL["bg_bot"], PAL["glass"], PAL["text"], self.toggle_autostart, w=self.W - 44, h=34, r=17, outline=PAL["border"])
        self.auto_btn.pack(pady=(0, 6))
        self.refresh_autostart()

        GlassPill(bot, "Свернуть в трей (снег останется)", PAL["bg_bot"], PAL["glass"], PAL["muted"], self.minimize_win, w=self.W - 44, h=34, r=17, outline=PAL["border"]).pack()
    def apply_preset(self, key):
        pr = PRESETS[key]
        self.config["preset"] = key
        self.config["trail_color"] = pr["trail"]
        self.config["click_color"] = pr["click"]
        self.config["rainbow_mode"] = pr["rainbow"]
        self.config["trail_power"] = pr["power"]
        self.save_config()

        self.sw_rgb.set_state(pr["rainbow"])
        self.sl_power.set_val(pr["power"])
        self.t_col_btn.set_props(fill=pr["trail"], fg=self.get_fg(pr["trail"]))
        self.c_col_btn.set_props(fill=pr["click"], fg=self.get_fg(pr["click"]))
        for k, b in self.preset_btns.items():
            act = (k == key)
            b.set_props(fill=PAL["accent"] if act else PAL["glass_hi"], fg="#060D1A" if act else PAL["text"], outline=PAL["accent"] if act else PAL["border"])

    def minimize_win(self):
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.bind("<Map>", self.restore_win)

    def restore_win(self, _=None):
        if self.root.state() == "normal":
            self.root.overrideredirect(True)
            self.root.unbind("<Map>")

    def set_cfg(self, k, v):
        self.config[k] = v
        self.save_config()

    def pick_trail_col(self):
        c = colorchooser.askcolor(title="Цвет снежинок курсора")[1]
        if c:
            self.set_cfg("trail_color", c)
            self.t_col_btn.set_props(fill=c, fg=self.get_fg(c))

    def pick_click_col(self):
        c = colorchooser.askcolor(title="Цвет салюта при клике")[1]
        if c:
            self.set_cfg("click_color", c)
            self.c_col_btn.set_props(fill=c, fg=self.get_fg(c))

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

    def draw_snowflake_shape(self, cv, x, y, r, col):
        cv.create_oval(x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55, fill=col, outline="")
        if r >= 1.8:
            d = r * 1.45
            k = r * 1.02
            cv.create_line(x - d, y, x + d, y, fill="#FFFFFF", width=1)
            cv.create_line(x, y - d, x, y + d, fill="#FFFFFF", width=1)
            cv.create_line(x - k, y - k, x + k, y + k, fill=col, width=1)
            cv.create_line(x - k, y + k, x + k, y - k, fill=col, width=1)

    def update_winter_bg(self):
        self.ui.delete("winter_fx")
        self.phase += 0.04
        for sx, sy, sp in self.stars:
            tw = int(120 + (math.sin(self.phase * 1.5 + sp) * 0.5 + 0.5) * 135)
            scol = f"#{tw:02x}{tw:02x}{min(255, tw + 20):02x}"
            self.ui.create_oval(sx - 1, sy - 1, sx + 1, sy + 1, fill=scol, outline="", tags="winter_fx")
        for s in self.bg_snow:
            s["y"] += s["s"]
            s["x"] += s["dx"] + math.sin(self.phase + s["y"] * 0.02) * 0.2
            if s["y"] > self.H - 12:
                s["y"], s["x"] = 14, random.randint(20, self.W - 20)
            self.ui.create_oval(s["x"] - s["r"], s["y"] - s["r"], s["x"] + s["r"], s["y"] + s["r"], fill="#E0F2FE", outline="", tags="winter_fx")
        self.ui.tag_raise("winter_fx")

    def animate(self):
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        lmb = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)
        rmb = bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
        self.hue += 0.12

        if self.config["click_enabled"] and ((lmb and not self.lmb_down) or (rmb and not self.rmb_down)):
            col = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["click_color"]
            self.spawn_snow(pt.x, pt.y, 26, 1.8, 6.2, col, random.randint(26, 44))
        self.lmb_down, self.rmb_down = lmb, rmb

        self.canvas.delete("all")
        if self.config["trail_enabled"]:
            col = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["trail_color"]
            if self.last_pos and math.hypot(pt.x - self.last_pos[0], pt.y - self.last_pos[1]) > 2:
                cnt = max(1, self.config["trail_power"] // 22)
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
                    self.draw_snowflake_shape(self.canvas, f["x"], f["y"], r, f["col"])
                alive.append(f)
        self.particles = alive[-260:]

        self.update_winter_bg()
        self.root.after(16, self.animate)

    def on_close(self):
        self.save_config()
        self.overlay.destroy()
        self.root.destroy()

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
