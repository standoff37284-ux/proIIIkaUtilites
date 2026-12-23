import tkinter as tk
from tkinter import colorchooser
import ctypes
from ctypes import wintypes
import math
import json
import os

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02

CONFIG_FILE = "proIIIka_config.json"

DEFAULT_CONFIG = {
    "user_name": "proIIIka",
    "trail_enabled": True,
    "trail_length": 25,
    "trail_width": 6,
    "trail_color": "#00f3ff",
    "rainbow_mode": False,
    "click_enabled": True,
    "click_radius": 45,
    "click_color": "#bd00ff"
}


class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.points = []
        self.ripples = []
        self.hue = 0.0
        self.lmb_down = False
        self.rmb_down = False

        self.root = tk.Tk()
        self.root.title("proIIIkaUtilites")
        self.root.geometry("400x580")
        self.root.configure(bg="#121218")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.overlay.geometry(f"{screen_w}x{screen_h}+0+0")
        self.overlay.attributes("-topmost", True)
        self.transparent_bg = "#010101"
        self.overlay.attributes("-transparentcolor", self.transparent_bg)
        self.overlay.configure(bg=self.transparent_bg)

        self.canvas = tk.Canvas(
            self.overlay,
            width=screen_w,
            height=screen_h,
            bg=self.transparent_bg,
            highlightthickness=0
        )
        self.canvas.pack()

        self.overlay.update_idletasks()
        self.make_click_through(self.overlay)

        self.build_ui()
        self.animate()

    def make_click_through(self, window):
        try:
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
            if hwnd == 0:
                hwnd = window.winfo_id()
            style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(
                hwnd,
                GWL_EXSTYLE,
                style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
            )
        except Exception:
            pass

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return {**DEFAULT_CONFIG, **data}
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def build_ui(self):
        header = tk.Frame(self.root, bg="#121218")
        header.pack(fill="x", padx=20, pady=(15, 5))
        tk.Label(
            header, text="proIIIkaUtilites", font=("Segoe UI", 16, "bold"),
            fg="#00f3ff", bg="#121218"
        ).pack(side="left")
        tk.Label(
            header, text="v1.0", font=("Segoe UI", 10, "bold"),
            fg="#bd00ff", bg="#121218"
        ).pack(side="right", pady=5)

        banner_border = tk.Frame(self.root, bg="#00f3ff", padx=2, pady=2)
        banner_border.pack(fill="x", padx=20, pady=10)

        banner_inner = tk.Frame(banner_border, bg="#1a1a24", padx=15, pady=12)
        banner_inner.pack(fill="both")

        tk.Label(
            banner_inner, text="OWNER EDITION", font=("Segoe UI", 8, "bold"),
            fg="#8a8a9e", bg="#1a1a24"
        ).pack()

        self.name_label = tk.Label(
            banner_inner, text=self.config["user_name"], font=("Segoe UI", 22, "bold"),
            fg="#ffffff", bg="#1a1a24"
        )
        self.name_label.pack(pady=(2, 6))

        name_edit_frame = tk.Frame(banner_inner, bg="#1a1a24")
        name_edit_frame.pack()
        self.name_entry = tk.Entry(
            name_edit_frame, font=("Segoe UI", 9), bg="#121218", fg="#00f3ff",
            insertbackground="#00f3ff", relief="flat", width=18, justify="center"
        )
        self.name_entry.insert(0, self.config["user_name"])
        self.name_entry.pack(side="left", padx=5, ipady=3)

        tk.Button(
            name_edit_frame, text="Обновить", font=("Segoe UI", 8, "bold"),
            bg="#bd00ff", fg="#ffffff", relief="flat", cursor="hand2",
            command=self.update_name
        ).pack(side="left", ipady=1, ipadx=6)

        card1 = tk.Frame(self.root, bg="#1a1a24", padx=15, pady=12)
        card1.pack(fill="x", padx=20, pady=8)

        self.trail_var = tk.BooleanVar(value=self.config["trail_enabled"])
        tk.Checkbutton(
            card1, text="Включить неоновый шлейф", variable=self.trail_var,
            font=("Segoe UI", 10, "bold"), fg="#ffffff", bg="#1a1a24",
            selectcolor="#121218", activebackground="#1a1a24", activeforeground="#00f3ff",
            command=self.sync_settings
        ).pack(anchor="w")

        self.rainbow_var = tk.BooleanVar(value=self.config["rainbow_mode"])
        tk.Checkbutton(
            card1, text="RGB Радужный перелив", variable=self.rainbow_var,
            font=("Segoe UI", 9), fg="#00f3ff", bg="#1a1a24",
            selectcolor="#121218", activebackground="#1a1a24", activeforeground="#00f3ff",
            command=self.sync_settings
        ).pack(anchor="w", pady=(2, 8))

        tk.Label(card1, text="Длина шлейфа:", font=("Segoe UI", 9), fg="#b0b0c0", bg="#1a1a24").pack(anchor="w")
        self.len_scale = tk.Scale(
            card1, from_=5, to=60, orient="horizontal", bg="#1a1a24", fg="#ffffff",
            troughcolor="#121218", highlightthickness=0, activebackground="#00f3ff",
            command=lambda _: self.sync_settings()
        )
        self.len_scale.set(self.config["trail_length"])
        self.len_scale.pack(fill="x")

        tk.Label(card1, text="Толщина линии:", font=("Segoe UI", 9), fg="#b0b0c0", bg="#1a1a24").pack(anchor="w", pady=(5, 0))
        self.width_scale = tk.Scale(
            card1, from_=2, to=16, orient="horizontal", bg="#1a1a24", fg="#ffffff",
            troughcolor="#121218", highlightthickness=0, activebackground="#00f3ff",
            command=lambda _: self.sync_settings()
        )
        self.width_scale.set(self.config["trail_width"])
        self.width_scale.pack(fill="x")

        self.trail_color_btn = tk.Button(
            card1, text="Цвет шлейфа", font=("Segoe UI", 9, "bold"),
            bg=self.config["trail_color"], fg="#121218", relief="flat", cursor="hand2",
            command=self.pick_trail_color
        )
        self.trail_color_btn.pack(fill="x", pady=(8, 0), ipady=2)

        card2 = tk.Frame(self.root, bg="#1a1a24", padx=15, pady=12)
        card2.pack(fill="x", padx=20, pady=8)

        self.click_var = tk.BooleanVar(value=self.config["click_enabled"])
        tk.Checkbutton(
            card2, text="Эффект кругов при клике", variable=self.click_var,
            font=("Segoe UI", 10, "bold"), fg="#ffffff", bg="#1a1a24",
            selectcolor="#121218", activebackground="#1a1a24", activeforeground="#bd00ff",
            command=self.sync_settings
        ).pack(anchor="w")

        self.click_color_btn = tk.Button(
            card2, text="Цвет кругов при клике", font=("Segoe UI", 9, "bold"),
            bg=self.config["click_color"], fg="#ffffff", relief="flat", cursor="hand2",
            command=self.pick_click_color
        )
        self.click_color_btn.pack(fill="x", pady=(8, 0), ipady=2)

        btn_frame = tk.Frame(self.root, bg="#121218")
        btn_frame.pack(fill="x", padx=20, pady=12)

        tk.Button(
            btn_frame, text="Свернуть окно (эффекты останутся)", font=("Segoe UI", 9, "bold"),
            bg="#252533", fg="#ffffff", relief="flat", cursor="hand2",
            command=self.root.iconify
        ).pack(fill="x", ipady=5)

    def update_name(self):
        new_name = self.name_entry.get().strip()
        if new_name:
            self.config["user_name"] = new_name
            self.name_label.config(text=new_name)
            self.save_config()

    def pick_trail_color(self):
        color = colorchooser.askcolor(title="Выбор цвета шлейфа")[1]
        if color:
            self.config["trail_color"] = color
            self.trail_color_btn.config(bg=color)
            self.save_config()

    def pick_click_color(self):
        color = colorchooser.askcolor(title="Выбор цвета кликов")[1]
        if color:
            self.config["click_color"] = color
            self.click_color_btn.config(bg=color)
            self.save_config()

    def sync_settings(self):
        self.config["trail_enabled"] = self.trail_var.get()
        self.config["rainbow_mode"] = self.rainbow_var.get()
        self.config["trail_length"] = self.len_scale.get()
        self.config["trail_width"] = self.width_scale.get()
        self.config["click_enabled"] = self.click_var.get()
        self.save_config()

    def hsv_to_hex(self, h):
        r = int((math.sin(h) * 0.5 + 0.5) * 255)
        g = int((math.sin(h + 2.094) * 0.5 + 0.5) * 255)
        b = int((math.sin(h + 4.188) * 0.5 + 0.5) * 255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def draw_trail(self, x, y):
        if not self.config["trail_enabled"]:
            self.points.clear()
            return
        self.points.append((x, y))
        max_len = self.config["trail_length"]
        if len(self.points) > max_len:
            self.points = self.points[-max_len:]
        if len(self.points) > 1:
            self.hue += 0.12
            base_width = self.config["trail_width"]
            for i in range(1, len(self.points)):
                ratio = i / len(self.points)
                w = max(1, int(base_width * ratio))
                col = self.hsv_to_hex(self.hue - (len(self.points) - i) * 0.15) if self.config["rainbow_mode"] else self.config["trail_color"]
                self.canvas.create_line(self.points[i - 1][0], self.points[i - 1][1], self.points[i][0], self.points[i][1], fill=col, width=w, capstyle=tk.ROUND)

    def draw_ripples(self):
        active_ripples = []
        for rp in self.ripples:
            rp["r"] += 3.5
            if rp["r"] < rp["max_r"]:
                r = rp["r"]
                w = max(1, int(3 * (1 - r / rp["max_r"])))
                self.canvas.create_oval(rp["x"] - r, rp["y"] - r, rp["x"] + r, rp["y"] + r, outline=self.config["click_color"], width=w)
                active_ripples.append(rp)
        self.ripples = active_ripples

    def animate(self):
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        x, y = pt.x, pt.y
        lmb_now = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)
        rmb_now = bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
        if self.config["click_enabled"] and ((lmb_now and not self.lmb_down) or (rmb_now and not self.rmb_down)):
            self.ripples.append({"x": x, "y": y, "r": 5, "max_r": self.config["click_radius"]})
        self.lmb_down = lmb_now
        self.rmb_down = rmb_now
        self.canvas.delete("all")
        self.draw_trail(x, y)
        self.draw_ripples()
        self.root.after(16, self.animate)

    def on_close(self):
        self.save_config()
        self.overlay.destroy()
        self.root.destroy()

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
