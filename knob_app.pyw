"""
Knob Remapper — AJAZZ AK980
Requirements: pip install pyautogui pystray pillow pycaw
Run as Administrator.
"""

import ctypes, ctypes.wintypes as wt
import threading, winreg, sys, os
import tkinter as tk
from tkinter import ttk, font as tkfont
import pyautogui
import pystray
from PIL import Image, ImageDraw

def _vk(code):
    ctypes.windll.user32.keybd_event(code, 0, 0, 0)
    ctypes.windll.user32.keybd_event(code, 0, 2, 0)

def change_vol(direction):
    _vk(0xAF if direction > 0 else 0xAE)

# ── Settings ──────────────────────────────────────────────────────────────────

SETTINGS = {
    "scroll_amount": 3,
}

# ── Forward ref for cycle ─────────────────────────────────────────────────────

def _do_cycle(): cycle()

# ── Actions ───────────────────────────────────────────────────────────────────

ACTIONS = {
    "Nothing":      lambda: None,
    "Vol Up":       lambda: change_vol(1),
    "Vol Down":     lambda: change_vol(-1),
    "Mute":         lambda: _vk(0xAD),
    "Scroll Up":    lambda: pyautogui.scroll( SETTINGS["scroll_amount"]),
    "Scroll Down":  lambda: pyautogui.scroll(-SETTINGS["scroll_amount"]),
    "Zoom In":      lambda: pyautogui.hotkey("ctrl", "="),
    "Zoom Out":     lambda: pyautogui.hotkey("ctrl", "-"),
    "Undo":         lambda: pyautogui.hotkey("ctrl", "z"),
    "Redo":         lambda: pyautogui.hotkey("ctrl", "y"),
    "Next Track":   lambda: _vk(0xB0),
    "Prev Track":   lambda: _vk(0xB1),
    "Play/Pause":   lambda: _vk(0xB3),
    "Next Profile": lambda: _do_cycle(),
}

ACTION_NAMES = list(ACTIONS.keys())

# ── Profiles ──────────────────────────────────────────────────────────────────

PROFILES = [
    {"name": "Volume",    "cw": "Vol Up",    "ccw": "Vol Down",   "click": "Mute",          "color": "#7C6AF7"},
    {"name": "Scroll",    "cw": "Scroll Up", "ccw": "Scroll Down","click": "Next Profile",  "color": "#F76A6A"},
    {"name": "Zoom",      "cw": "Zoom In",   "ccw": "Zoom Out",   "click": "Next Profile",  "color": "#43C59E"},
    {"name": "Undo/Redo", "cw": "Redo",      "ccw": "Undo",       "click": "Next Profile",  "color": "#F0A500"},
    {"name": "Media",     "cw": "Next Track","ccw": "Prev Track", "click": "Play/Pause",    "color": "#EF6C9E"},
    {"name": "Custom",    "cw": "Vol Up",    "ccw": "Vol Down",   "click": "Nothing",       "color": "#60BFFF"},
]

_idx     = 0
_hook    = None
_running = True
_app     = None
_tray    = None

def current(): return PROFILES[_idx]

def cycle():
    global _idx
    _idx = (_idx + 1) % len(PROFILES)
    if _app: _app.after(0, _app.update_ui)

def set_idx(i):
    global _idx
    _idx = i
    if _app: _app.after(0, _app.update_ui)

def act_cw():    threading.Thread(target=ACTIONS[current()["cw"]],    daemon=True).start()
def act_ccw():   threading.Thread(target=ACTIONS[current()["ccw"]],   daemon=True).start()
def act_click(): threading.Thread(target=ACTIONS[current()["click"]], daemon=True).start()

# ── Hook ──────────────────────────────────────────────────────────────────────

WH_KEYBOARD_LL  = 13
WM_KEYDOWN      = 0x0100
WM_SYSKEYDOWN   = 0x0104

class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD),
                ("flags",  wt.DWORD), ("time",     wt.DWORD),
                ("dwExtraInfo", ctypes.POINTER(wt.ULONG))]

HOOKPROC = ctypes.CFUNCTYPE(wt.LPARAM, ctypes.c_int, wt.WPARAM, wt.LPARAM)

def hook_proc(nCode, wParam, lParam):
    if nCode >= 0 and wParam in (WM_KEYDOWN, WM_SYSKEYDOWN):
        vk = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents.vkCode
        if vk == 0xAF: act_cw();    return 1
        if vk == 0xAE: act_ccw();   return 1
        if vk == 0xAD: act_click(); return 1
    return ctypes.windll.user32.CallNextHookEx(None, nCode, wParam, ctypes.c_longlong(lParam))

_proc_ref = HOOKPROC(hook_proc)

def start_hook():
    global _hook
    _hook = ctypes.windll.user32.SetWindowsHookExW(WH_KEYBOARD_LL, _proc_ref, None, 0)
    msg   = wt.MSG()
    while _running:
        r = ctypes.windll.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
        if r <= 0: break
        ctypes.windll.user32.TranslateMessage(ctypes.byref(msg))
        ctypes.windll.user32.DispatchMessageW(ctypes.byref(msg))
    if _hook: ctypes.windll.user32.UnhookWindowsHookEx(_hook)

# ── Startup ───────────────────────────────────────────────────────────────────

REG_KEY  = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_NAME = "KnobRemapper"
APP_PATH = os.path.abspath(__file__)

def is_startup():
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_READ)
        winreg.QueryValueEx(k, REG_NAME); winreg.CloseKey(k); return True
    except: return False

def toggle_startup():
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE)
    if is_startup():
        winreg.DeleteValue(k, REG_NAME)
    else:
        pw = sys.executable.replace("python.exe", "pythonw.exe")
        winreg.SetValueEx(k, REG_NAME, 0, winreg.REG_SZ, f'"{pw}" "{APP_PATH}"')
    winreg.CloseKey(k)
    if _app: _app.after(0, _app.update_startup_btn)

# ── Tray ──────────────────────────────────────────────────────────────────────

TRAY_COLORS = [p["color"] for p in PROFILES]

def make_tray_icon(idx=0):
    img  = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, 60, 60], fill=TRAY_COLORS[idx % len(TRAY_COLORS)])
    draw.text((26, 22), PROFILES[idx]["name"][0], fill="white")
    return img

def show_window():
    if _app:
        _app.after(0, lambda: (_app.deiconify(), _app.lift(), _app.focus_force()))

def quit_app():
    global _running
    _running = False
    if _tray: _tray.stop()
    if _app:  _app.after(0, _app.destroy)
    ctypes.windll.user32.PostQuitMessage(0)

def start_tray():
    global _tray
    menu = pystray.Menu(
        pystray.MenuItem("Open", lambda icon, item: show_window(), default=True),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", lambda icon, item: quit_app()),
    )
    _tray = pystray.Icon("knob_remap", make_tray_icon(0), "Knob Remapper", menu)
    _tray.run()

# ── GUI ───────────────────────────────────────────────────────────────────────

BG  = "#0E0E12"
BG2 = "#1A1A22"
BG3 = "#24242F"
BG4 = "#2E2E3E"
FG  = "#F0EFF8"
DIM = "#6B6A7A"

class KnobApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Knob Remapper")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.geometry("380x600")
        self.protocol("WM_DELETE_WINDOW", self.hide_to_tray)

        self.f_title = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_big   = tkfont.Font(family="Segoe UI", size=20, weight="bold")
        self.f_body  = tkfont.Font(family="Segoe UI", size=9)
        self.f_small = tkfont.Font(family="Segoe UI", size=8)
        self.f_btn   = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.f_mono  = tkfont.Font(family="Consolas",  size=8)

        self._build()
        self.update_ui()

    # ── build ─────────────────────────────────────────────────────────────────

    def _build(self):
        # Fixed header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=20, pady=(14, 8))
        tk.Label(hdr, text="⬡  KNOB REMAPPER", font=self.f_title, bg=BG, fg=DIM).pack(side="left")
        tk.Label(hdr, text="AK980", font=self.f_mono, bg=BG, fg=DIM).pack(side="right")

        # ── Scrollable canvas ─────────────────────────────────────────────────
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self.vsb    = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True, padx=(0, 0))

        self.inner = tk.Frame(self.canvas, bg=BG)
        self._win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>", self._on_inner_resize)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self._build_inner()

        # Fixed bottom bar
        bar = tk.Frame(self, bg=BG2)
        bar.pack(fill="x", side="bottom")
        inner_bar = tk.Frame(bar, bg=BG2)
        inner_bar.pack(fill="x", padx=20, pady=8)
        tk.Label(inner_bar, text="● ACTIVE", font=self.f_small, bg=BG2, fg="#43C59E").pack(side="left")
        tk.Label(inner_bar, text="✕ closes to tray", font=self.f_small, bg=BG2, fg=DIM).pack(side="left", padx=10)
        self.btn_startup = tk.Button(inner_bar, text="", font=self.f_small,
            bg=BG3, fg=FG, relief="flat", bd=0, padx=10, pady=4,
            cursor="hand2", command=toggle_startup)
        self.btn_startup.pack(side="right")
        self.update_startup_btn()

    def _build_inner(self):
        p = self.inner

        # Active card
        card = tk.Frame(p, bg=BG2, padx=16, pady=14)
        card.pack(fill="x", padx=20, pady=(0, 10))
        tk.Label(card, text="ACTIVE PROFILE", font=self.f_small, bg=BG2, fg=DIM).pack(anchor="w")
        self.lbl_name = tk.Label(card, text="", font=self.f_big, bg=BG2, fg=FG)
        self.lbl_name.pack(anchor="w", pady=(2, 10))
        hints = tk.Frame(card, bg=BG2)
        hints.pack(fill="x")
        self.h_cw    = self._hint(hints, "↑ CW")
        self.h_ccw   = self._hint(hints, "↓ CCW")
        self.h_click = self._hint(hints, "● CLICK")

        # Profile buttons
        tk.Label(p, text="PROFILES", font=self.f_small, bg=BG, fg=DIM).pack(anchor="w", padx=20, pady=(0, 4))
        bf = tk.Frame(p, bg=BG)
        bf.pack(fill="x", padx=20, pady=(0, 10))
        self.btns = []
        for i, pr in enumerate(PROFILES):
            btn = tk.Button(bf, text=pr["name"], font=self.f_btn,
                bg=BG3, fg=FG, activebackground=pr["color"], activeforeground="#0E0E12",
                relief="flat", bd=0, padx=10, pady=8, cursor="hand2",
                command=lambda i=i: set_idx(i))
            btn.grid(row=i//3, column=i%3, padx=3, pady=3, sticky="ew")
            self.btns.append(btn)
        bf.columnconfigure(0, weight=1); bf.columnconfigure(1, weight=1); bf.columnconfigure(2, weight=1)

        # Sensitivity
        sf = tk.Frame(p, bg=BG2, padx=16, pady=12)
        sf.pack(fill="x", padx=20, pady=(0, 10))
        tk.Label(sf, text="SENSITIVITY", font=self.f_small, bg=BG2, fg=DIM).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        # Scroll slider
        tk.Label(sf, text="Scroll", font=self.f_body, bg=BG2, fg=FG, width=7, anchor="w").grid(row=1, column=0, sticky="w")
        self.var_scroll = tk.IntVar(value=SETTINGS["scroll_amount"])
        tk.Scale(sf, from_=1, to=20, orient="horizontal", variable=self.var_scroll,
            bg=BG2, fg=FG, troughcolor=BG3, highlightthickness=0,
            activebackground="#F76A6A", bd=0, sliderrelief="flat", showvalue=False,
            command=lambda v: (SETTINGS.update({"scroll_amount": int(v)}),
                               self.lbl_sv.config(text=f"{int(float(v))} lines"))
        ).grid(row=1, column=1, sticky="ew", padx=8)
        self.lbl_sv = tk.Label(sf, text=f"{SETTINGS['scroll_amount']} lines",
            font=self.f_mono, bg=BG2, fg=DIM, width=8, anchor="e")
        self.lbl_sv.grid(row=1, column=2, sticky="e")

        sf.columnconfigure(1, weight=1)

        # Custom profile editor
        self.custom_frame = tk.Frame(p, bg=BG2, padx=16, pady=12)
        tk.Label(self.custom_frame, text="CUSTOM PROFILE", font=self.f_small,
                 bg=BG2, fg=DIM).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self.custom_vars = {}
        for r, (key, label) in enumerate([("cw","↑ CW"), ("ccw","↓ CCW"), ("click","● CLICK")]):
            tk.Label(self.custom_frame, text=label, font=self.f_body, bg=BG2, fg=FG,
                     width=8, anchor="w").grid(row=r+1, column=0, sticky="w", pady=3)
            var = tk.StringVar(value=PROFILES[5][key])
            self.custom_vars[key] = var
            combo = ttk.Combobox(self.custom_frame, textvariable=var,
                values=ACTION_NAMES, state="readonly", font=self.f_body, width=18)
            combo.grid(row=r+1, column=1, sticky="ew", padx=(8, 0), pady=3)
            combo.bind("<<ComboboxSelected>>", self._save_custom)
        self.custom_frame.columnconfigure(1, weight=1)

    def _hint(self, parent, label):
        f = tk.Frame(parent, bg=BG3, padx=8, pady=5)
        f.pack(side="left", expand=True, fill="x", padx=(0, 5))
        tk.Label(f, text=label, font=self.f_small, bg=BG3, fg=DIM).pack(anchor="w")
        v = tk.Label(f, text="—", font=self.f_btn, bg=BG3, fg=FG)
        v.pack(anchor="w")
        return v

    def _on_inner_resize(self, e):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_resize(self, e):
        self.canvas.itemconfig(self._win_id, width=e.width)

    def _on_mousewheel(self, e):
        self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _save_custom(self, _=None):
        for key, var in self.custom_vars.items():
            PROFILES[5][key] = var.get()
        self.update_ui()

    # ── update ────────────────────────────────────────────────────────────────

    def update_ui(self):
        pr = current()
        c  = pr["color"]
        self.lbl_name.config(text=pr["name"], fg=c)
        self.h_cw.config(text=pr["cw"])
        self.h_ccw.config(text=pr["ccw"])
        self.h_click.config(text=pr["click"])
        for i, btn in enumerate(self.btns):
            btn.config(bg=PROFILES[i]["color"] if i == _idx else BG3,
                       fg="#0E0E12"            if i == _idx else FG)
        if _idx == 5:
            self.custom_frame.pack(fill="x", padx=20, pady=(0, 10))
        else:
            self.custom_frame.pack_forget()
        if _tray:
            _tray.icon  = make_tray_icon(_idx)
            _tray.title = f"Knob · {pr['name']}"

    def update_startup_btn(self):
        if is_startup():
            self.btn_startup.config(text="✓ Runs at Startup", fg="#43C59E")
        else:
            self.btn_startup.config(text="+ Add to Startup",  fg=DIM)

    def hide_to_tray(self):
        self.withdraw()

# ── Combobox style ────────────────────────────────────────────────────────────

def style_widgets(root):
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure("TCombobox",
        fieldbackground=BG3, background=BG3, foreground=FG,
        selectbackground=BG4, selectforeground=FG,
        bordercolor=BG4, arrowcolor=FG, relief="flat")
    s.map("TCombobox", fieldbackground=[("readonly", BG3)])
    s.configure("TScrollbar", background=BG3, troughcolor=BG, bordercolor=BG, arrowcolor=DIM)

# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    threading.Thread(target=start_hook, daemon=True).start()
    threading.Thread(target=start_tray, daemon=True).start()

    _app = KnobApp()
    style_widgets(_app)
    _app.mainloop()

    _running = False
    ctypes.windll.user32.PostQuitMessage(0)
