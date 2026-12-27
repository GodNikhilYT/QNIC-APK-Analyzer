import colorsys, hashlib, json, math, os, random, sys, time, threading, webbrowser
from pathlib import Path
# windowed .exe mein console nahi hota, isliye stdout/stderr None hote hain
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk
from analyzer import analyze
from report import make_pdf

NAME, VERSION, AUTHOR = "QNIC APK Analyzer", "1.37.1", "Nikhil Choudhary"
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
LOGO, ICO = str(BASE / "assets/QNIC.png"), str(BASE / "assets/QNIC.ico")
CONF = Path(os.getenv("APPDATA", str(Path.home()))) / "qnic_settings.json"
THEMES = {"Dark": ("#0b1220", "#141d30", "#e6edf7", "#2f81f7"),
          "Light": ("#f4f6fb", "#ffffff", "#172033", "#1f6feb"),
          "Cyber Green": ("#07110b", "#0f1f15", "#d7ffe4", "#1f9d55")}
HISTORY = CONF.with_name("qnic_history.json")
FONTS = ["Segoe UI", "Arial", "Calibri", "Verdana", "Consolas"]
FIELDS = ["Analyst name", "Designation", "Organisation", "Reference no.", "Contact / email", "Remarks"]
ABOUT = f"{NAME}\nVersion {VERSION}\n\nDeveloper: Nikhil Choudhary\nCourse: MCA"
GITHUB = "https://github.com/GodNikhilYT"
LINKEDIN = "https://linkedin.com/in/nikhil-choudhary-mca-student-java-developer"

ICONS = {}

def icon(name, color):
    if (name, color) not in ICONS:
        im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        line = lambda *p: d.line(p, fill=color, width=8, joint="curve")
        ring = lambda *p: d.ellipse(p, outline=color, width=8)
        if name == "shield":
            line(40, 6, 70, 18, 66, 52, 40, 74, 14, 52, 10, 18, 40, 6, 70, 18)
            line(26, 38, 36, 49, 55, 29)
        elif name == "scan":
            for x, y, a, b in ((8, 8, 18, 18), (72, 8, -18, 18), (8, 72, 18, -18), (72, 72, -18, -18)):
                line(x, y + b, x, y, x + a, y)
            ring(24, 24, 50, 50)
            line(46, 46, 58, 58)
        elif name == "chart":
            line(10, 8, 10, 70, 74, 70)
            line(20, 54, 34, 38, 48, 48, 70, 18)
        elif name == "key":
            ring(34, 8, 74, 48)
            line(40, 40, 10, 70, 24, 74)
            line(22, 58, 32, 68)
        elif name == "globe":
            ring(8, 8, 72, 72)
            ring(26, 8, 54, 72)
            line(10, 40, 70, 40)
        elif name == "clock":
            ring(8, 8, 72, 72)
            line(40, 22, 40, 42, 55, 50)
        elif name == "pdf":
            line(18, 8, 48, 8, 66, 26, 66, 72, 18, 72, 18, 8, 30, 8)
            line(28, 42, 54, 42)
            line(28, 56, 54, 56)
        elif name == "gear":
            for x, y in ((40, 4), (40, 76), (4, 40), (76, 40), (15, 15), (65, 65), (15, 65), (65, 15)):
                line(40, 40, x, y)
            d.ellipse((18, 18, 62, 62), fill=color)
            d.ellipse((31, 31, 49, 49), fill=(0, 0, 0, 0))
        ICONS[(name, color)] = ImageTk.PhotoImage(im.resize((20, 20), Image.LANCZOS))
    return ICONS[(name, color)]

class RoundButton(tk.Canvas):
    icon_name, icon_color = None, "white"

    def __init__(self, master, text, command, width=130, height=38):
        super().__init__(master, width=width, height=height, highlightthickness=0, cursor="hand2")
        self.text, self.command, self.w, self.h = text, command, width, height
        self.color, self.fg, self.font = "#2f81f7", "white", ("Segoe UI", 10, "bold")
        self.inset, self.hover, self.job = 1, False, None
        self.bind("<Button-1>", lambda e: (self.pop(), self.after(120, self.command)))
        self.bind("<Enter>", lambda e: self.set_hover(True))
        self.bind("<Leave>", lambda e: self.set_hover(False))

    def style(self, color, fg, bg, font):
        self.color, self.fg, self.font = color, fg, font
        self.configure(bg=bg)
        self.paint()

    def set_hover(self, on):
        self.hover = on
        self.paint()

    def paint(self):
        self.delete("all")
        i = self.inset
        x1, y1, x2, y2 = i, i, self.w - i, self.h - i
        r = (y2 - y1) / 2
        pts = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        self.create_polygon(pts, smooth=True, fill=self.color, outline="white" if self.hover else self.color, width=2)
        if not self.icon_name:
            self.create_text(self.w / 2, self.h / 2, text=self.text, fill=self.fg, font=self.font)
            return
        label = self.create_text(self.w / 2 + 13, self.h / 2, text=self.text, fill=self.fg, font=self.font)
        self.create_image(self.bbox(label)[0] - 15, self.h / 2, image=icon(self.icon_name, self.icon_color))

    def pop(self, step=6):
        if self.job:
            self.after_cancel(self.job)
        self.inset = 1 + step
        self.paint()
        self.job = self.after(30, self.pop, step - 1) if step > 0 else None

class SegmentBar(tk.Canvas):
    COUNT = 40

    def __init__(self, master):
        super().__init__(master, height=20, highlightthickness=0)
        self.filled, self.limit, self.job, self.empty = 0, 0.0, None, "#141d30"
        self.bind("<Configure>", lambda e: self.paint())

    def paint(self):
        self.delete("all")
        step = self.winfo_width() / self.COUNT
        for i in range(self.COUNT):
            color = self.empty
            if i < self.filled:
                r, g, b = colorsys.hsv_to_rgb(0.62 - 0.29 * i / self.COUNT, 0.85, 1)
                color = f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"
                if i == self.filled - 1 and self.job:
                    color = "white"
            self.create_rectangle(i * step + 2, 2, (i + 1) * step - 2, 18, fill=color, width=0)

    def cancel(self):
        if self.job:
            self.after_cancel(self.job)
            self.job = None

    def start(self):
        self.cancel()
        self.filled, self.limit = 0, 1.0
        self.run(False)

    def stop(self):
        self.cancel()
        self.run(True)

    def run(self, finishing):
        top = self.COUNT if finishing else max(1, min(self.COUNT - 1, int(self.limit * self.COUNT)))
        if self.filled < top:
            self.filled += 1
        if finishing and self.filled >= self.COUNT:
            self.job = None
        else:
            self.job = self.after(20 if finishing else 90, self.run, finishing)
        self.paint()

    def reset(self):
        self.cancel()
        self.filled = 0
        self.paint()

class App:
    def __init__(self, root):
        self.root, self.r, self.busy = root, None, False
        self.cfg = {"theme": "Dark", "font": "Segoe UI", "size": 10}
        try:
            self.cfg.update(json.loads(CONF.read_text()))
        except (OSError, ValueError):
            pass
        root.title(f"{NAME} v{VERSION} - {AUTHOR}")
        root.geometry("1050x680")
        try:
            root.iconbitmap(default=ICO)
        except tk.TclError:
            pass
        self.logo = ImageTk.PhotoImage(Image.open(LOGO).resize((72, 72)))
        head = ttk.Frame(root, padding=10)
        head.pack(fill="x")
        ttk.Label(head, image=self.logo).pack(side="left")
        ttk.Label(head, text=NAME, style="Title.TLabel").pack(side="left", padx=12)
        self.buttons, self.tab_buttons = [], []
        for text, cmd in (("Settings", self.settings), ("Download PDF", self.ask_user), ("Open APK", self.pick)):
            button = RoundButton(head, text, cmd, 160)
            button.icon_name = {"Settings": "gear", "Download PDF": "pdf", "Open APK": "scan"}[text]
            button.pack(side="right", padx=4)
            self.buttons.append(button)
        row = ttk.Frame(root, padding=(12, 0))
        row.pack(fill="x")
        self.greet = tk.Canvas(row, width=270, height=40, highlightthickness=0)
        self.part, self.frame = "Morning", 0
        self.greet.pack(side="left")
        self.clock = tk.Canvas(row, width=560, height=40, highlightthickness=0)
        self.clock.pack(side="right")
        self.tick()
        self.animate_greeting()
        self.risk = ttk.Label(root, text="", style="Risk.TLabel", padding=(12, 4))
        self.risk.pack(fill="x")
        self.progress = SegmentBar(root)
        self.progress.pack(fill="x", padx=10)
        self.tabbar = ttk.Frame(root)
        self.tabbar.pack(fill="x", padx=10, pady=(8, 0))
        self.tabs = ttk.Notebook(root, style="Hidden.TNotebook")
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        def tree(name, cols):
            t = ttk.Treeview(self.tabs, columns=cols, show="headings")
            for c in cols:
                t.heading(c, text=c)
                t.column(c, width=200 if c == cols[0] else 750)
            self.tabs.add(t, text=name)
            return t
        self.info = tree("Overview", ("Field", "Value"))
        self.graph = tk.Canvas(self.tabs, highlightthickness=0)
        self.graph.bind("<Configure>", lambda e: self.draw())
        self.tabs.add(self.graph, text="Graphs")
        self.perms = tree("Permissions", ("Permission", "Meaning"))
        self.links = tree("Links", ("No.", "URL"))
        self.batch = tree("Batch", ("File", "Status"))
        self.batch.column("File", width=420)
        self.batch.column("Status", width=520)
        self.batch.bind("<Double-1>", self.open_result)
        self.results = {}
        page = ttk.Frame(self.tabs)
        self.tabs.add(page, text="History")
        actions = ttk.Frame(page)
        actions.pack(fill="x", pady=6)
        ttk.Button(actions, text="Clear history", command=self.clear_history).pack(side="left", padx=4)
        ttk.Button(actions, text="Clear all data", command=self.clear_all).pack(side="left", padx=4)
        self.history_view = ttk.Treeview(page, columns=("Date and time", "Activity", "Details"), show="headings")
        for column, width in (("Date and time", 180), ("Activity", 120), ("Details", 650)):
            self.history_view.heading(column, text=column)
            self.history_view.column(column, width=width)
        self.history_view.pack(fill="both", expand=True)
        try:
            self.history = json.loads(HISTORY.read_text())
        except (OSError, ValueError):
            self.history = []
        self.show_history()
        for i, name in enumerate(["Overview", "Graphs", "Permissions", "Links", "Batch", "History"]):
            button = RoundButton(self.tabbar, name, lambda i=i: self.tabs.select(i), 148, 34)
            button.icon_name = ["shield", "chart", "key", "globe", "scan", "clock"][i]
            button.pack(side="left", padx=4)
            self.tab_buttons.append(button)
        self.tabs.bind("<<NotebookTabChanged>>", lambda e: self.paint_tabs(True))
        self.menu()
        self.keys()
        self.apply()

    def menu(self):
        bar = tk.Menu(self.root)
        def add(label, items):
            m = tk.Menu(bar, tearoff=0)
            for text, cmd, key in items:
                m.add_command(label=text, command=cmd, accelerator=key)
            bar.add_cascade(label=label, menu=m)
        add("File", [("Open APK", self.pick, "Ctrl+O"), ("Download PDF", self.ask_user, "Ctrl+S"), ("Clear", self.clear, "Ctrl+L"), ("Clear history", self.clear_history, ""), ("Clear all data", self.clear_all, ""), ("Exit", self.root.destroy, "Ctrl+Q")])
        add("View", [(n, lambda i=i: self.tabs.select(i), f"Ctrl+{i+1}") for i, n in enumerate(["Overview", "Graphs", "Permissions", "Links", "Batch", "History"])])
        add("Settings", [("Theme and font", self.settings, "Ctrl+,"), ("Next theme", self.next_theme, "Ctrl+T")])
        add("About", [("About", self.about, "F1")])
        self.root.config(menu=bar)

    def keys(self):
        binds = {"<Control-o>": self.pick, "<Control-s>": self.ask_user, "<Control-l>": self.clear,
                 "<Control-q>": self.root.destroy, "<Control-comma>": self.settings, "<Control-t>": self.next_theme, "<F1>": self.about}
        for i in range(6):
            binds[f"<Control-Key-{i+1}>"] = lambda i=i: self.tabs.select(i)
        for k, f in binds.items():
            self.root.bind_all(k, lambda e, f=f: f())

    def apply(self):
        bg, card, fg, accent = THEMES.get(self.cfg["theme"], THEMES["Dark"])
        font = (self.cfg["font"], self.cfg["size"])
        s = ttk.Style()
        s.theme_use("clam")
        s.configure(".", background=bg, foreground=fg, fieldbackground=card, font=font)
        s.configure("Title.TLabel", font=(font[0], font[1] + 10, "bold"), foreground=accent)
        s.configure("Risk.TLabel", font=(font[0], font[1] + 4, "bold"))
        s.configure("TButton", background=accent, foreground="white", padding=8)
        s.configure("TNotebook.Tab", padding=(14, 6), background=card)
        s.map("TNotebook.Tab", background=[("selected", accent)], foreground=[("selected", "white")])
        s.configure("Treeview", background=card, foreground=fg, rowheight=font[1] * 2 + 8)
        s.configure("Treeview.Heading", background=accent, foreground="white", font=font)
        s.map("TCombobox", fieldbackground=[("readonly", card)])
        self.root.configure(bg=bg)
        self.greet.configure(bg=bg)
        self.clock.configure(bg=bg)
        self.progress.empty = card
        self.progress.configure(bg=bg)
        self.progress.paint()
        s.layout("Hidden.TNotebook.Tab", [])
        s.configure("Hidden.TNotebook", borderwidth=0, tabmargins=0)
        for button in self.buttons:
            button.style(accent, "white", bg, (font[0], font[1], "bold"))
        self.paint_tabs()
        self.graph.configure(bg=card)
        self.draw()

    def paint_tabs(self, animate=False):
        bg, card, fg, _ = THEMES.get(self.cfg["theme"], THEMES["Dark"])
        colors = ["#2f81f7", "#16a085", "#e8590c", "#8e44ad", "#d63384", "#b8860b"]
        current = self.tabs.index("current")
        for i, button in enumerate(self.tab_buttons):
            on = i == current
            button.icon_color = "white" if on else colors[i]
            button.style(colors[i] if on else card, "white" if on else fg, bg, (self.cfg["font"], self.cfg["size"], "bold" if on else "normal"))
            if on and animate:
                button.pop()

    def draw(self):
        c = self.graph
        c.delete("all")
        c.configure(bg="#0e1117")
        if not self.r:
            return
        fam = self.cfg["font"]
        w, h = max(c.winfo_width(), 700), max(c.winfo_height(), 400)
        UP, DOWN, AMB, GRID, FG, DIM = "#26a69a", "#ef5350", "#f0b90b", "#1f2733", "#d1d4dc", "#787b86"
        def text(x, y, s, color=FG, size=9, bold=False, anchor="w"):
            c.create_text(x, y, text=s, fill=color, anchor=anchor, font=(fam, size, "bold" if bold else "normal"))
        def line(*p, color=GRID, width=1, dash=None):
            c.create_line(*p, fill=color, width=width, dash=dash)
        tone = lambda s: DOWN if s >= 8 else AMB if s >= 4 else UP

        score = self.r["score"]
        text(12, 16, self.r["info"][0][1][:30], FG, 13, True)
        text(w * 0.42, 16, f"SCORE {score}   {self.r['level']}", tone(score), 13, True)

        right = w - (230 if w > 850 else 10)
        x0, x1, y0, y1 = 12, right - 40, 40, int(h * 0.66)
        top = max(12, score + 2)
        py = lambda v: y1 - (y1 - y0) * v / top
        for v in range(0, top + 1, 2):
            line(x0, py(v), x1, py(v))
            text(x1 + 8, py(v), v, DIM)
        for level, col, name in ((4, AMB, "MEDIUM"), (8, DOWN, "HIGH")):
            line(x0, py(level), x1, py(level), color=col, dash=(5, 4))
            text(x0 + 4, py(level) - 8, name, col, 8)
        items = self.r["risky"]
        step = (x1 - x0) / max(len(items), 6)
        total, points = 0, [(x0, py(0))]
        for n, (name, pts, _) in enumerate(items):
            x = x0 + step * (n + 0.5)
            col = DOWN if pts >= 3 else AMB if pts == 2 else UP
            line(x, py(total + pts) - 8, x, py(total) + 8, color=col)
            c.create_rectangle(x - step * 0.28, py(total + pts), x + step * 0.28, py(total), fill=col, outline=col)
            total += pts
            text(x, py(total) - 16, f"+{pts}", col, 9, True, "center")
            text(x, y1 + 12 + (n % 2) * 12, name.replace("REQUEST_", "").replace("BIND_", "")[:18], DIM, 8, anchor="center")
            points.append((x, py(total)))
        if len(points) > 1:
            line(*points, color="#2962ff", width=2)
            line(x0, py(total), x1, py(total), color=tone(score), dash=(2, 3))
        else:
            text((x0 + x1) / 2, (y0 + y1) / 2, "Koi risky permission nahi mili", DIM, 11, anchor="center")

        if w > 850:
            line(right, 36, right, h - 8)
            text(right + 12, 48, "WATCHLIST", DIM, 9, True)
            ranked = sorted(self.results.values(), key=lambda r: -r["score"])
            for n, r in enumerate(ranked[:int((h - 80) // 26)]):
                y = 76 + n * 26
                tag = f"watch{n}"
                c.create_rectangle(right + 4, y - 12, w - 4, y + 12, fill="#1c2432" if r["sha"] == self.r["sha"] else "#0e1117", width=0, tags=tag)
                c.create_text(right + 12, y, text=r["info"][0][1][:20], fill=FG, anchor="w", font=(fam, 8), tags=tag)
                c.create_text(w - 12, y, text=r["score"], fill=tone(r["score"]), anchor="e", font=(fam, 10, "bold"), tags=tag)
                c.tag_bind(tag, "<Button-1>", lambda e, r=r: self.root.after_idle(self.select_watch, r))
                c.tag_bind(tag, "<Enter>", lambda e: c.config(cursor="hand2"))
                c.tag_bind(tag, "<Leave>", lambda e: c.config(cursor=""))

        counts = [(k, self.r["sha"].count(k)) for k in "0123456789abcdef"]
        v0, base = y1 + 40, h - 20
        text(x0, v0, "SHA-256 VOLUME (visual only)", DIM, 8, True)
        peak = max(v for _, v in counts)
        step, last = (x1 - x0) / 16, 0
        for n, (k, v) in enumerate(counts):
            x = x0 + step * n
            c.create_rectangle(x + 3, base - (base - v0 - 14) * v / peak, x + step - 3, base,
                               fill="#1f6f68" if v >= last else "#8c3836", width=0)
            text(x + step / 2, base + 10, k, DIM, 8, anchor="center")
            last = v

        def cross(e):
            c.delete("cross")
            if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                c.create_line(e.x, y0, e.x, y1, fill=DIM, dash=(3, 3), tags="cross")
                c.create_line(x0, e.y, x1, e.y, fill=DIM, dash=(3, 3), tags="cross")
                c.create_text(x1 + 26, e.y, text=f"{(y1 - e.y) * top / (y1 - y0):.1f}", fill="white", font=(fam, 9, "bold"), tags="cross")
        c.bind("<Motion>", cross)
        c.bind("<Leave>", lambda e: c.delete("cross"))

    def tick(self):
        now = time.localtime()
        hour = now.tm_hour
        part = "Morning" if 5 <= hour < 12 else "Afternoon" if 12 <= hour < 17 else "Evening" if 17 <= hour < 21 else "Night"
        self.part = part
        self.root.after(1000, self.tick)

    def animate_greeting(self):
        c = self.greet
        c.delete("all")
        self.frame += 1
        pulse = (math.sin(self.frame / 6) + 1) / 2
        color = {"Morning": "#f59e0b", "Afternoon": "#f97316", "Evening": "#ec4899", "Night": "#8b7cf6"}[self.part]
        g = 1 + 2 * pulse
        x, y = 24, 20
        if self.part == "Night":
            c.create_oval(x - 10, y - 10, x + 10, y + 10, fill="#c4b5fd", width=0)
            c.create_oval(x - 4, y - 13, x + 14, y + 5, fill=c["bg"], width=0)
            for n, (sx, sy) in enumerate(((40, 10), (44, 28), (36, 20))):
                size = 1 + 2 * abs(math.sin(self.frame / 5 + n * 2))
                c.create_line(sx - size, sy, sx + size, sy, fill=color)
                c.create_line(sx, sy - size, sx, sy + size, fill=color)
        else:
            if self.part == "Evening":
                y = 22 + 2 * math.sin(self.frame / 8)
            for n in range(8):
                a = n * math.pi / 4 + self.frame / 15
                if self.part == "Evening" and math.sin(a) > 0.1:
                    continue
                r = 12 + 3 * pulse
                c.create_line(x + 9 * math.cos(a), y + 9 * math.sin(a), x + r * math.cos(a), y + r * math.sin(a), fill=color, width=2)
            c.create_oval(x - 7, y - 7, x + 7, y + 7, fill=color, width=0)
            if self.part == "Evening":
                c.create_rectangle(8, 27, 42, 37, fill=c["bg"], width=0)
                c.create_line(8, 27, 42, 27, fill=color, width=2)
        c.create_text(58, 20, anchor="w", text=f"Good {self.part}!", fill=color, font=(self.cfg["font"], 14, "bold"))
        self.draw_clock(pulse)
        self.root.after(80, self.animate_greeting)

    def draw_clock(self, pulse):
        c = self.clock
        c.delete("all")
        now = time.localtime()
        font = (self.cfg["font"], 11, "bold")
        g = 1 + 1.5 * pulse

        def card(x1, x2, color, label):
            c.create_text(x1 + 40, 20, text=label, anchor="w", fill=color, font=font)

        blue, green, gold = "#2f81f7", "#22c55e", "#f59e0b"
        card(0, 160, gold, time.strftime("%A", now))
        y = 20 - 2 * pulse
        c.create_oval(14, y - 7, 28, y + 7, outline=gold, width=2)
        c.create_oval(19, y - 2, 23, y + 2, fill=gold, width=0)

        card(168, 368, blue, time.strftime("%d %b %Y", now))
        c.create_rectangle(181, 12, 199, 30, outline=blue, width=2)
        c.create_rectangle(181, 12, 199, 17, fill=blue, width=0)
        for x in (185, 195):
            c.create_line(x, 8, x, 14, fill=blue, width=2)
        c.create_text(190, 24, text=now.tm_mday, fill=blue, font=(self.cfg["font"], 7, "bold"))

        card(376, 560, green, time.strftime("%I:%M:%S %p", now))
        c.create_oval(386, 8, 410, 32, outline=green, width=2)
        for turn, length, width in ((now.tm_sec / 60, 10, 1), (now.tm_min / 60, 8, 2), ((now.tm_hour % 12 + now.tm_min / 60) / 12, 5, 2)):
            a = turn * 2 * math.pi
            c.create_line(398, 20, 398 + length * math.sin(a), 20 - length * math.cos(a), fill=green, width=width)

    def show_history(self):
        self.history_view.delete(*self.history_view.get_children())
        for row in reversed(self.history):
            self.history_view.insert("", "end", values=row)

    def save_history(self):
        try:
            HISTORY.write_text(json.dumps(self.history))
        except OSError:
            pass
        self.show_history()

    def log_activity(self, action, detail):
        self.history = (self.history + [[time.strftime("%d-%m-%Y %I:%M:%S %p"), action, detail]])[-200:]
        self.save_history()

    def clear_history(self):
        if messagebox.askyesno(NAME, "Poori history delete karni hai?"):
            self.history = []
            self.save_history()

    def clear_all(self):
        if self.busy:
            return
        if messagebox.askyesno(NAME, "Current results aur history dono delete karne hain?"):
            self.clear()
            self.history = []
            self.save_history()

    def select_watch(self, r):
        if self.busy:
            return
        self.graph.config(cursor="")
        self.clear_view()
        self.show(r)

    def clear(self):
        if self.busy:
            return
        self.results = {}
        self.progress.reset()
        self.batch.delete(*self.batch.get_children())
        self.clear_view()

    def clear_view(self):
        self.r = None
        for t in (self.info, self.perms, self.links):
            t.delete(*t.get_children())
        self.risk.config(text="", foreground="")
        self.draw()

    def pick(self):
        if self.busy:
            return
        paths = filedialog.askopenfilenames(filetypes=[("Android APK", "*.apk")])
        if not paths:
            return
        self.busy = True
        self.clear_view()
        self.progress.start()
        seen = {sha: r["info"][0][1] for sha, r in self.results.items()}
        done, now = [], {"text": "Starting..."}
        def work():
            for i, path in enumerate(paths, 1):
                name = os.path.basename(path)
                now["text"] = f"Scanning {i}/{len(paths)}: {name}"
                now["limit"] = i / len(paths)
                try:
                    h = hashlib.sha256()
                    with open(path, "rb") as f:
                        for chunk in iter(lambda: f.read(1 << 20), b""):
                            h.update(chunk)
                    sha = h.hexdigest()
                    if sha in seen:
                        done.append((name, f"SKIPPED - same as {seen[sha]}", None))
                        continue
                    r = analyze(path)
                    seen[sha] = name
                    done.append((name, f"{r['level']} (score {r['score']})", r))
                except Exception as e:
                    done.append((name, f"FAILED - {e}", None))
        t = threading.Thread(target=work, daemon=True)
        t.start()
        overlay = self.hack_animation()
        started = time.time()
        def wait():
            if t.is_alive() or time.time() - started < 2.5:
                self.risk.config(text=now["text"])
                self.progress.limit = now.get("limit", 0.05)
                return self.root.after(200, wait)
            self.busy = False
            self.progress.stop()
            overlay.destroy()
            last = None
            for name, status, r in done:
                self.log_activity("Scan", f"{name} - {status}")
                if r:
                    self.results[r["sha"]] = last = r
                    self.batch.insert("", "end", iid=r["sha"], values=(name, status))
                else:
                    self.batch.insert("", "end", values=(name, status))
            skipped = sum(s.startswith("SKIPPED") for _, s, _ in done)
            failed = sum(s.startswith("FAILED") for _, s, _ in done)
            if last:
                self.show(last)
            else:
                self.risk.config(text="Koi naya APK scan nahi hua", foreground="")
            if len(paths) > 1 or skipped or failed:
                self.tabs.select(self.batch)
                self.risk.config(text=f"Scanned: {len(done) - skipped - failed}  |  Skipped: {skipped}  |  Failed: {failed}  (report ke liye row par double-click)", foreground="")
        wait()

    def open_result(self, event):
        r = self.results.get(self.batch.focus())
        if r and not self.busy:
            self.clear_view()
            self.show(r)
            self.tabs.select(0)

    def hack_animation(self):
        c = tk.Canvas(self.root, bg="black", highlightthickness=0)
        c.place(in_=self.tabs, relx=0, rely=0, relwidth=1, relheight=1)
        steps = ["Opening APK", "Reading manifest", "Checking permissions", "Extracting links", "Hashing SHA-256", "Building report"]
        drops, start = {}, time.time()
        def frame():
            if not c.winfo_exists():
                return
            w, h = c.winfo_width(), c.winfo_height()
            c.delete("all")
            for x in range(10, w, 22):
                y = drops.get(x, random.randint(-h - 1, 0)) + 18
                drops[x] = y if y < h + 150 else 0
                for k in range(8):
                    c.create_text(x, y - k * 18, text=random.choice("01ABCDEF<>/#$"), font=("Consolas", 11),
                                  fill="#b6ffcb" if k == 0 else f"#00{max(40, 220 - k * 26):02x}30")
            n = min(int((time.time() - start) / 0.4), len(steps) - 1)
            c.create_rectangle(w / 2 - 210, h / 2 - 95, w / 2 + 210, h / 2 + 95, fill="#020a04", outline="#00ff66", width=2)
            for i, s in enumerate(steps[:n + 1]):
                c.create_text(w / 2 - 190, h / 2 - 72 + i * 28, anchor="w", fill="#00ff66", font=("Consolas", 12),
                              text=f"> {s}{'...' if i == n else '  [OK]'}")
            c.after(70, frame)
        c.after(20, frame)
        return c

    def show(self, r):
        self.r = r
        for row in r["info"] + [("Certificate", c) for c in r["certs"]]:
            self.info.insert("", "end", values=row)
        for n, x in enumerate(r["risky"], 1):
            self.perms.insert("", "end", values=(f"R{n}. {x[0]}", x[2]))
        for n, link in enumerate(r["links"], 1):
            self.links.insert("", "end", values=(n, link))
        color = {"HIGH": "#e5484d", "MEDIUM": "#e8a317", "LOW": "#2ea043"}[r["level"]]
        self.risk.config(text=f"Risk: {r['level']}   |   Score: {r['score']}", foreground=color)
        self.draw()

    def dialog(self, title):
        d = tk.Toplevel(self.root, bg=THEMES.get(self.cfg["theme"], THEMES["Dark"])[0])
        d.title(title)
        d.transient(self.root)
        d.grab_set()
        d.bind("<Escape>", lambda e: d.destroy())
        box = ttk.Frame(d, padding=15)
        box.pack(fill="both", expand=True)
        return d, box

    def ask_user(self):
        if self.busy or not self.results:
            return messagebox.showinfo(NAME, "Pehle APK analyze karo.")
        d, box = self.dialog("Report details")
        entries, chosen = {}, {"logo": ""}
        for i, name in enumerate(FIELDS):
            ttk.Label(box, text=name).grid(row=i, column=0, sticky="w", pady=3)
            entries[name] = ttk.Entry(box, width=40)
            entries[name].grid(row=i, column=1, pady=3)
        label = ttk.Label(box, text="No organisation logo")
        label.grid(row=6, column=1, sticky="w")
        def choose():
            p = filedialog.askopenfilename(parent=d, filetypes=[("Image", "*.png *.jpg *.jpeg")])
            if p:
                chosen["logo"] = p
                label.config(text=Path(p).name)
        ttk.Button(box, text="Organisation logo", command=choose).grid(row=6, column=0, pady=6)
        def save():
            user = [(k, e.get().strip()) for k, e in entries.items()]
            if not all(v for _, v in user[:3]):
                return messagebox.showwarning(NAME, "Name, Designation aur Organisation bharna zaroori hai.", parent=d)
            out = filedialog.asksaveasfilename(parent=d, defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="APK_Report.pdf")
            if not out:
                return
            try:
                make_pdf(out, list(self.results.values()), [(k, v or "-") for k, v in user], chosen["logo"], LOGO, VERSION, style.get(), [self.batch.item(i, "values") for i in self.batch.get_children()])
            except Exception as e:
                return messagebox.showerror("PDF error", str(e), parent=d)
            self.log_activity("PDF saved", Path(out).name)
            d.destroy()
            webbrowser.open(Path(out).as_uri())
        style = ttk.Combobox(box, values=["Navy", "Cyber Green", "Crimson"], state="readonly", width=16)
        style.set("Navy")
        ttk.Label(box, text="PDF theme").grid(row=7, column=0, sticky="w")
        style.grid(row=7, column=1, sticky="w")
        ttk.Button(box, text="Download PDF", command=save).grid(row=8, column=1, sticky="e")

    def save_cfg(self):
        try:
            CONF.write_text(json.dumps(self.cfg))
        except OSError:
            pass

    def next_theme(self):
        names = list(THEMES)
        self.cfg["theme"] = names[(names.index(self.cfg["theme"]) + 1) % len(names)]
        self.apply()
        self.save_cfg()

    def settings(self):
        d, box = self.dialog("Settings")
        picks = {}
        for i, (key, values) in enumerate((("theme", list(THEMES)), ("font", FONTS), ("size", [9, 10, 11, 12, 14]))):
            ttk.Label(box, text=key.title()).grid(row=i, column=0, sticky="w", pady=4)
            picks[key] = ttk.Combobox(box, values=values, state="readonly")
            picks[key].set(self.cfg[key])
            picks[key].grid(row=i, column=1, padx=8)
        def ok():
            self.cfg = {"theme": picks["theme"].get(), "font": picks["font"].get(), "size": int(picks["size"].get())}
            self.apply()
            self.save_cfg()
            d.destroy()
        ttk.Button(box, text="Apply", command=ok).grid(row=3, column=1, sticky="e", pady=8)

    def about(self):
        d, box = self.dialog("About")
        ttk.Label(box, image=self.logo).pack()
        ttk.Label(box, text=ABOUT, justify="center").pack(pady=8)
        ttk.Button(box, text="GitHub", command=lambda: webbrowser.open(GITHUB)).pack(fill="x", pady=2)
        ttk.Button(box, text="LinkedIn", command=lambda: webbrowser.open(LINKEDIN)).pack(fill="x", pady=2)

def splash(root):
    s = tk.Toplevel(root)
    s.overrideredirect(True)
    w, h = 420, 440
    s.geometry(f"{w}x{h}+{(s.winfo_screenwidth() - w) // 2}+{(s.winfo_screenheight() - h) // 2}")
    c = tk.Canvas(s, width=w, height=h, bg="#0b1220", highlightthickness=2, highlightbackground="#2f81f7")
    c.pack()
    s.logo = ImageTk.PhotoImage(Image.open(LOGO).resize((220, 220)))
    c.create_image(w / 2, 140, image=s.logo)
    c.create_text(w / 2, 285, text=NAME, fill="#2f81f7", font=("Segoe UI", 20, "bold"))
    c.create_text(w / 2, 320, text=f"Version {VERSION}", fill="#e6edf7", font=("Segoe UI", 11))
    c.create_text(w / 2, 347, text=f"Developed by {AUTHOR}", fill="#e6edf7", font=("Segoe UI", 12, "bold"))
    c.create_rectangle(60, 385, w - 60, 393, fill="#141d30", width=0)
    bar = c.create_rectangle(60, 385, 60, 393, fill="#2ea043", width=0)
    status = c.create_text(w / 2, 415, text="Loading...", fill="#8b98ad", font=("Segoe UI", 9))

    def step(n=0):
        c.coords(bar, 60, 385, 60 + (w - 120) * n / 100, 393)
        c.itemconfig(status, text=f"Loading... {n}%")
        if n < 100:
            return s.after(25, step, n + 1)
        s.destroy()
        root.deiconify()
        root.lift()
        root.focus_force()
    step()

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    App(root)
    splash(root)
    root.mainloop()