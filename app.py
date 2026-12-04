import ctypes
import math
import random
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

from questions import QUESTIONS

WHITE = "#ffffff"
INK = "#1a1a1a"
GRAY = "#5f6368"
LINE = "#c4c4c4"
PANEL = "#eceff1"
BLUE = "#0d56d6"
BLUE_DARK = "#0a43a8"
BLUE_LIGHT = "#eef4ff"
DISABLED = "#b4c3e6"
GREEN = "#1e7e34"
GREEN_LIGHT = "#e8f5ec"
RED = "#c5221f"
RED_LIGHT = "#fdeceb"
AMBER = "#b26a00"

LETTERS = "ABCD"
TOPICS = list(dict.fromkeys(x.topic for x in QUESTIONS))
BODY_PAD = 76

DIRECTIONS = (
    "Choose the answer which you think is correct each question.\n\n"
    "Use the question list at the bottom to navigate to other questions.\n\n"
    "Use Mark to flag a question.\n\n"
    "Keyboard: A-D or 1-4 to answer, left and right arrows to move, Esc to close a panel."
)

OPTION_STYLE = {
    "normal": dict(border=INK, width=1, fill=WHITE, ring=INK, disc=WHITE, letter=INK, text=INK),
    "hover": dict(border=BLUE, width=2, fill=BLUE_LIGHT, ring=BLUE, disc=WHITE, letter=BLUE, text=INK),
    "right": dict(border=GREEN, width=2, fill=GREEN_LIGHT, ring=GREEN, disc=GREEN, letter=WHITE, text=INK),
    "wrong": dict(border=RED, width=2, fill=RED_LIGHT, ring=RED, disc=RED, letter=WHITE, text=INK),
    "dim": dict(border=LINE, width=1, fill=WHITE, ring=LINE, disc=WHITE, letter=GRAY, text=GRAY),
}


def round_points(x1, y1, x2, y2, r, steps=10):
    points = []
    corners = ((x2 - r, y1 + r, -90), (x2 - r, y2 - r, 0), (x1 + r, y2 - r, 90), (x1 + r, y1 + r, 180))
    for cx, cy, start in corners:
        for step in range(steps + 1):
            angle = math.radians(start + 90 * step / steps)
            points += [cx + r * math.cos(angle), cy + r * math.sin(angle)]
    return points


class DashedLine(tk.Canvas):
    def __init__(self, master, color=INK, bg=WHITE):
        super().__init__(master, height=4, bg=bg, highlightthickness=0)
        self.color = color
        self.bind("<Configure>", self.draw)

    def draw(self, event):
        self.delete("all")
        self.create_line(0, 2, event.width, 2, dash=(9, 5), width=2, fill=self.color)


class Pill(tk.Canvas):
    def __init__(self, master, text, command, font, fill=BLUE, fg=WHITE, hover=BLUE_DARK,
                 outline=None, padx=28, pady=9, bg=WHITE, widest=None):
        width = font.measure(widest or text) + 2 * padx
        height = font.metrics("linespace") + 2 * pady
        super().__init__(master, width=width, height=height, bg=bg, highlightthickness=0,
                         cursor="hand2")
        self.command = command
        self.fill = fill
        self.hover = hover
        self.outline = outline or fill
        self.enabled = True
        self.shape = self.create_polygon(
            round_points(2, 2, width - 2, height - 2, (height - 4) // 2),
            fill=fill, outline=self.outline, width=2)
        self.label = self.create_text(width // 2, height // 2, text=text, fill=fg, font=font)
        self.bind("<Button-1>", self.on_click)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_click(self, _event):
        if self.enabled:
            self.command()

    def on_enter(self, _event):
        if self.enabled:
            self.itemconfigure(self.shape, fill=self.hover)

    def on_leave(self, _event):
        if self.enabled:
            self.itemconfigure(self.shape, fill=self.fill)

    def set_text(self, text):
        self.itemconfigure(self.label, text=text)

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        color = self.fill if enabled else DISABLED
        self.itemconfigure(self.shape, fill=color, outline=color if not enabled else self.outline)


class OptionRow(tk.Canvas):
    def __init__(self, master, letter, text, letter_font, text_font, on_click):
        super().__init__(master, height=60, bg=WHITE, highlightthickness=0, cursor="hand2")
        self.letter = letter
        self.text = text
        self.letter_font = letter_font
        self.text_font = text_font
        self.state = "normal"
        self.locked = False
        self.drawn_width = 0
        self.bind("<Configure>", self.on_configure)
        self.bind("<Button-1>", lambda _e: on_click(letter))
        self.bind("<Enter>", lambda _e: self.hover(True))
        self.bind("<Leave>", lambda _e: self.hover(False))

    def on_configure(self, event):
        if event.width != self.drawn_width:
            self.drawn_width = event.width
            self.draw()

    def hover(self, inside):
        if not self.locked:
            self.set_state("hover" if inside else "normal")

    def set_state(self, state):
        self.state = state
        self.draw()

    def lock(self, state):
        self.locked = True
        self.configure(cursor="arrow")
        self.set_state(state)

    def draw(self):
        width = self.drawn_width
        if width < 120:
            return
        style = OPTION_STYLE[self.state]
        self.delete("all")
        text_id = self.create_text(66, 0, text=self.text, anchor="nw", width=width - 66 - 22,
                                   font=self.text_font, fill=style["text"])
        box = self.bbox(text_id)
        text_height = box[3] - box[1]
        height = max(60, text_height + 30)
        self.coords(text_id, 66, (height - text_height) // 2)
        shape = self.create_polygon(round_points(3, 3, width - 3, height - 3, 12),
                                    fill=style["fill"], outline=style["border"], width=style["width"])
        self.tag_lower(shape)
        mid = height // 2
        self.create_oval(20, mid - 15, 50, mid + 15, fill=style["disc"], outline=style["ring"], width=2)
        self.create_text(35, mid, text=self.letter, font=self.letter_font, fill=style["letter"])
        if int(self["height"]) != height:
            self.configure(height=height)


class ScrollArea(tk.Frame):
    def __init__(self, master, on_resize):
        super().__init__(master, bg=WHITE)
        self.on_resize = on_resize
        self.canvas = tk.Canvas(self, bg=WHITE, highlightthickness=0, yscrollincrement=24)
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=WHITE)
        self.window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self.update_region)
        self.canvas.bind("<Configure>", self.resize)

    def update_region(self, _event=None):
        need = max(self.inner.winfo_reqheight(), 1)
        view = self.canvas.winfo_height()
        self.canvas.configure(scrollregion=(0, 0, self.canvas.winfo_width(), need))
        if need > view:
            if not self.bar.winfo_ismapped():
                self.bar.pack(side="right", fill="y", before=self.canvas)
        elif self.bar.winfo_ismapped():
            self.bar.pack_forget()
            self.canvas.yview_moveto(0)

    def resize(self, event):
        self.canvas.itemconfigure(self.window, width=event.width)
        self.on_resize(event.width)
        self.update_region()

    def overflows(self):
        return self.inner.winfo_reqheight() > self.canvas.winfo_height()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Reviewer")
        self.configure(bg=WHITE)
        self.minsize(760, 560)
        self.setup_fonts()
        self.setup_style()

        self.mode = "start"
        self.scroller = None
        self.wrappers = []
        self.content_width = 1000
        self.pool = []
        self.answers = {}
        self.marked = set()
        self.index = 0
        self.question = None
        self.rows = {}
        self.missed_idx = []
        self.start_time = time.monotonic()
        self.end_time = None
        self.timer_hidden = False
        self.timer_job = None
        self.scroll_job = None
        self.overlay = None
        self.overlay_name = None
        self.header = None
        self.footer = None

        self.topic_var = tk.StringVar(value="All")
        self.shuffle_var = tk.BooleanVar(value=False)
        self.count_var = tk.IntVar(value=len(QUESTIONS))

        self.stage = tk.Frame(self, bg=WHITE)
        self.stage.pack(fill="both", expand=True)

        self.bind("<Key>", self.on_key)
        self.bind_all("<MouseWheel>", self.on_wheel)
        self.bind_all("<Button-4>", self.on_wheel)
        self.bind_all("<Button-5>", self.on_wheel)

        self.place_window()
        self.show_start()

    def pick(self, names, fallback):
        available = set(tkfont.families(self))
        return next((name for name in names if name in available), fallback)

    def setup_fonts(self):
        default = tkfont.nametofont("TkDefaultFont").actual("family")
        sans = self.pick(("Segoe UI", "Helvetica Neue", "Arial", "Noto Sans", "Liberation Sans",
                          "DejaVu Sans"), default)
        serif = self.pick(("Noto Serif", "Georgia", "Cambria", "Times New Roman", "Liberation Serif",
                           "DejaVu Serif"), "Times")

        def make(family, size, weight="normal", underline=False):
            return tkfont.Font(family=family, size=size, weight=weight, underline=underline)

        self.ui = make(sans, 11)
        self.ui_bold = make(sans, 11, "bold")
        self.ui_small = make(sans, 10)
        self.ui_small_bold = make(sans, 10, "bold")
        self.ui_link = make(sans, 10, underline=True)
        self.ui_timer = make(sans, 17, "bold")
        self.pill = make(sans, 11, "bold")
        self.serif_q = make(serif, 15)
        self.serif = make(serif, 13)
        self.serif_bold = make(serif, 13, "bold")
        self.serif_title = make(serif, 28, "bold")
        self.serif_score = make(serif, 34, "bold")

    def setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Plain.TRadiobutton", background=WHITE, foreground=INK, font=self.ui,
                        focuscolor=WHITE)
        style.map("Plain.TRadiobutton", background=[("active", WHITE)])
        style.configure("Plain.TCheckbutton", background=WHITE, foreground=INK, font=self.ui,
                        focuscolor=WHITE)
        style.map("Plain.TCheckbutton", background=[("active", WHITE)])
        style.configure("Vertical.TScrollbar", background="#cfcfcf", troughcolor=WHITE,
                        bordercolor=WHITE, arrowcolor=GRAY, relief="flat")

    def place_window(self):
        width = min(1100, self.winfo_screenwidth() - 80)
        height = min(780, self.winfo_screenheight() - 100)
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 2 - 20)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def clear(self):
        for job in (self.timer_job, self.scroll_job):
            if job is not None:
                self.after_cancel(job)
        self.timer_job = None
        self.scroll_job = None
        for child in self.stage.winfo_children():
            child.destroy()
        self.wrappers = []
        self.scroller = None
        self.overlay = None
        self.overlay_name = None
        self.rows = {}

    def make_scroller(self):
        area = ScrollArea(self.stage, self.rewrap)
        area.pack(fill="both", expand=True)
        self.scroller = area
        return area

    def wrapped(self, parent, pad, cap=None, **kw):
        label = tk.Label(parent, justify="left", anchor="w", **kw)
        self.wrappers.append((label, pad, cap))
        self.apply_wrap(label, pad, cap)
        return label

    def apply_wrap(self, label, pad, cap):
        size = self.content_width - pad
        if cap:
            size = min(size, cap)
        label.configure(wraplength=max(180, size))

    def rewrap(self, width):
        self.content_width = width
        alive = []
        for entry in self.wrappers:
            if entry[0].winfo_exists():
                self.apply_wrap(*entry)
                alive.append(entry)
        self.wrappers = alive

    def make_bar(self, parent):
        bar = tk.Frame(parent, bg=WHITE)
        bar.columnconfigure(0, weight=1, uniform="bar")
        bar.columnconfigure(1, weight=0)
        bar.columnconfigure(2, weight=1, uniform="bar")
        return bar

    def make_header(self):
        header = tk.Frame(self.stage, bg=WHITE)
        header.pack(fill="x")
        bar = self.make_bar(header)
        bar.pack(fill="x", padx=28, pady=(12, 8))
        DashedLine(header).pack(fill="x")
        self.header = header
        return bar

    def make_footer(self):
        footer = tk.Frame(self.stage, bg=WHITE)
        footer.pack(side="bottom", fill="x")
        DashedLine(footer).pack(fill="x")
        bar = self.make_bar(footer)
        bar.pack(fill="x", padx=28, pady=10)
        self.footer = footer
        return bar

    def on_key(self, event):
        key = event.keysym
        if key == "Escape":
            self.close_overlay()
            return
        if self.mode == "quiz":
            if len(key) == 1 and key.upper() in LETTERS:
                self.choose(key.upper())
            elif key in ("1", "2", "3", "4"):
                self.choose(LETTERS[int(key) - 1])
            elif key == "Right":
                self.next_question()
            elif key == "Left":
                self.go_to(self.index - 1)
            elif key in ("Return", "KP_Enter", "space") and self.index in self.answers:
                self.next_question()
        elif self.mode == "start" and key in ("Return", "KP_Enter"):
            self.start_quiz()

    def on_wheel(self, event):
        area = self.scroller
        if area is None or not area.winfo_exists() or not area.overflows():
            return
        if event.num == 4:
            step = -1
        elif event.num == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1
        area.canvas.yview_scroll(step * 2, "units")

    def close_overlay(self):
        if self.overlay is not None and self.overlay.winfo_exists():
            self.overlay.destroy()
        self.overlay = None
        self.overlay_name = None

    def topic_pool(self):
        topic = self.topic_var.get()
        return [x for x in QUESTIONS if topic == "All" or x.topic == topic]

    def on_topic(self):
        total = len(self.topic_pool())
        self.spin.configure(to=total)
        self.count_var.set(total)
        self.of_label.configure(text=f"of {total}")

    def show_start(self):
        self.mode = "start"
        self.clear()
        bar = self.make_header()
        tk.Label(bar, text="Reviewer", font=self.ui_bold, bg=WHITE, fg=INK).grid(
            row=0, column=0, sticky="w")
        area = self.make_scroller()
        page = tk.Frame(area.inner, bg=WHITE)
        page.pack(pady=46)
        tk.Frame(page, bg=WHITE, width=540, height=1).pack()

        tk.Label(page, text="Reviewer", font=self.serif_title, bg=WHITE, fg=INK).pack(anchor="w")
        tk.Label(page, text=f"{len(QUESTIONS)} questions in the Term 2 TLE exam, covering "
                            + " and ".join(TOPICS) + ".",
                 font=self.serif, bg=WHITE, fg=GRAY).pack(anchor="w", pady=(4, 0))
        tk.Frame(page, bg=INK, height=2).pack(fill="x", pady=(16, 20))

        tk.Label(page, text="Section", font=self.ui_bold, bg=WHITE, fg=INK).pack(anchor="w")
        for name in ["All", *TOPICS]:
            count = len(QUESTIONS) if name == "All" else sum(1 for x in QUESTIONS if x.topic == name)
            ttk.Radiobutton(page, text=f"{name}  ({count} questions)", value=name,
                            variable=self.topic_var, command=self.on_topic,
                            style="Plain.TRadiobutton", takefocus=False).pack(anchor="w", pady=3)

        tk.Label(page, text="Number of questions", font=self.ui_bold, bg=WHITE,
                 fg=INK).pack(anchor="w", pady=(20, 5))
        row = tk.Frame(page, bg=WHITE)
        row.pack(anchor="w")
        total = len(self.topic_pool())
        self.spin = tk.Spinbox(row, from_=1, to=total, width=5, font=self.ui,
                               textvariable=self.count_var, relief="solid", bd=1,
                               highlightthickness=0)
        self.spin.pack(side="left")
        self.of_label = tk.Label(row, text=f"of {total}", font=self.ui, bg=WHITE, fg=GRAY)
        self.of_label.pack(side="left", padx=10)

        ttk.Checkbutton(page, text="Shuffle question order", variable=self.shuffle_var,
                        style="Plain.TCheckbutton", takefocus=False).pack(anchor="w", pady=(20, 0))

        Pill(page, "Start", self.start_quiz, self.pill, padx=44, pady=10).pack(anchor="w", pady=(28, 0))
        tk.Label(page, text="Press Enter to begin.", font=self.ui_small, bg=WHITE,
                 fg=GRAY).pack(anchor="w", pady=(10, 0))

    def start_quiz(self):
        pool = self.topic_pool()
        if self.shuffle_var.get():
            random.shuffle(pool)
        try:
            count = int(self.spin.get())
        except ValueError:
            count = len(pool)
        self.begin(pool[:max(1, min(count, len(pool)))])

    def begin(self, pool):
        self.pool = pool
        self.answers = {}
        self.marked = set()
        self.index = 0
        self.start_time = time.monotonic()
        self.end_time = None
        self.show_quiz()

    def clock(self):
        end = self.end_time if self.end_time is not None else time.monotonic()
        seconds = int(end - self.start_time)
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def timer_text(self):
        return "--:--" if self.timer_hidden else self.clock()

    def tick(self):
        self.timer_job = None
        if self.mode == "quiz" and self.timer_label.winfo_exists():
            self.timer_label.configure(text=self.timer_text())
            self.timer_job = self.after(1000, self.tick)

    def toggle_timer(self):
        self.timer_hidden = not self.timer_hidden
        self.timer_toggle.configure(text="Show" if self.timer_hidden else "Hide")
        self.timer_label.configure(text=self.timer_text())

    def answered_text(self):
        return f"Answered {len(self.answers)} of {len(self.pool)}"

    def show_quiz(self):
        self.mode = "quiz"
        self.clear()
        question = self.pool[self.index]
        self.question = question
        total = len(self.pool)
        last = self.index == total - 1

        bar = self.make_header()
        left = tk.Frame(bar, bg=WHITE)
        left.grid(row=0, column=0, sticky="w")
        tk.Label(left, text=f"Section: {question.topic}", font=self.ui_bold, bg=WHITE,
                 fg=INK).pack(anchor="w")
        directions = tk.Label(left, text="Directions \u25be", font=self.ui_link, bg=WHITE, fg=INK,
                              cursor="hand2")
        directions.pack(anchor="w")
        directions.bind("<Button-1>", lambda _e: self.toggle_directions())

        mid = tk.Frame(bar, bg=WHITE)
        mid.grid(row=0, column=1)
        self.timer_label = tk.Label(mid, text=self.timer_text(), font=self.ui_timer, bg=WHITE, fg=INK)
        self.timer_label.pack()
        self.timer_toggle = tk.Label(mid, text="Show" if self.timer_hidden else "Hide",
                                     font=self.ui_link, bg=WHITE, fg=GRAY, cursor="hand2")
        self.timer_toggle.pack()
        self.timer_toggle.bind("<Button-1>", lambda _e: self.toggle_timer())

        Pill(bar, "Exit", self.confirm_exit, self.pill, fill=WHITE, fg=INK, hover="#ececec",
             outline=INK, padx=20, pady=6).grid(row=0, column=2, sticky="e")

        fbar = self.make_footer()
        self.answered_label = tk.Label(fbar, text=self.answered_text(), font=self.ui, bg=WHITE, fg=INK)
        self.answered_label.grid(row=0, column=0, sticky="w")
        self.nav_pill = Pill(fbar, f"Question {self.index + 1} of {total}  \u25b4", self.toggle_nav,
                             self.pill, fill=INK, hover="#3a3a3a", padx=24, pady=8)
        self.nav_pill.grid(row=0, column=1)
        buttons = tk.Frame(fbar, bg=WHITE)
        buttons.grid(row=0, column=2, sticky="e")
        self.next_pill = Pill(buttons, "Finish" if last else "Next", self.next_question, self.pill,
                              widest="Finish", padx=26, pady=8)
        self.next_pill.pack(side="right")
        self.back_pill = Pill(buttons, "Back", lambda: self.go_to(self.index - 1), self.pill,
                              widest="Finish", padx=26, pady=8)
        self.back_pill.pack(side="right", padx=(0, 10))
        self.back_pill.set_enabled(self.index > 0)

        split = tk.Frame(self.stage, bg=WHITE)
        split.pack(fill="both", expand=True)
        split.columnconfigure(0, weight=5, uniform="pane")
        split.columnconfigure(2, weight=6, uniform="pane")
        split.rowconfigure(0, weight=1)

        left_pane = tk.Frame(split, bg=WHITE)
        left_pane.grid(row=0, column=0, sticky="nsew", padx=(40, 36), pady=30)
        prompt = tk.Label(left_pane, text=question.text, font=self.serif_q, bg=WHITE, fg=INK,
                          justify="left", anchor="nw", wraplength=380)
        prompt.pack(anchor="nw", fill="x")
        left_pane.bind("<Configure>", lambda e: prompt.configure(wraplength=max(180, e.width - 4)))
        tk.Frame(split, bg=LINE, width=1).grid(row=0, column=1, sticky="ns")

        right_pane = tk.Frame(split, bg=WHITE)
        right_pane.grid(row=0, column=2, sticky="nsew")
        qbar = tk.Frame(right_pane, bg=PANEL)
        qbar.pack(fill="x")
        qrow = tk.Frame(qbar, bg=PANEL)
        qrow.pack(fill="x", padx=(36, 40), pady=10)
        tk.Label(qrow, text=str(self.index + 1), font=self.ui_bold, bg=INK, fg=WHITE, width=3,
                 pady=3).pack(side="left")
        mark = tk.Frame(qrow, bg=PANEL, cursor="hand2")
        mark.pack(side="left", padx=16)
        self.bookmark = tk.Canvas(mark, width=16, height=20, bg=PANEL, highlightthickness=0,
                                  cursor="hand2")
        self.bookmark.pack(side="left")
        mark_label = tk.Label(mark, text="Mark", font=self.ui, bg=PANEL, fg=INK,
                              cursor="hand2")
        mark_label.pack(side="left", padx=(6, 0))
        for widget in (mark, self.bookmark, mark_label):
            widget.bind("<Button-1>", lambda _e: self.toggle_mark())
        self.draw_bookmark()
        DashedLine(right_pane).pack(fill="x")

        area = ScrollArea(right_pane, self.rewrap)
        area.pack(fill="both", expand=True)
        self.scroller = area
        body = tk.Frame(area.inner, bg=WHITE)
        body.pack(fill="x", padx=(36, 40), pady=(24, 30))
        for letter, text in question.options.items():
            row = OptionRow(body, letter, text, self.ui_bold, self.serif, self.choose)
            row.pack(fill="x", pady=6)
            self.rows[letter] = row
        self.feedback_host = tk.Frame(body, bg=WHITE)
        self.feedback_host.pack(fill="x", pady=(14, 0))

        if self.index in self.answers:
            self.apply_answer(scroll=False)
        self.timer_job = self.after(1000, self.tick)

    def draw_bookmark(self):
        self.bookmark.delete("all")
        fill = RED if self.index in self.marked else ""
        outline = RED if self.index in self.marked else INK
        self.bookmark.create_polygon(3, 2, 13, 2, 13, 17, 8, 13, 3, 17, fill=fill, outline=outline,
                                     width=2)

    def toggle_mark(self):
        if self.index in self.marked:
            self.marked.discard(self.index)
        else:
            self.marked.add(self.index)
        self.draw_bookmark()

    def choose(self, letter):
        if self.mode != "quiz" or self.index in self.answers:
            return
        self.answers[self.index] = letter
        self.apply_answer()

    def apply_answer(self, scroll=True):
        question = self.question
        letter = self.answers[self.index]
        for key, row in self.rows.items():
            if key == question.answer:
                row.lock("right")
            elif key == letter:
                row.lock("wrong")
            else:
                row.lock("dim")
        self.answered_label.configure(text=self.answered_text())
        self.show_feedback(question, letter)
        if scroll:
            self.scroll_job = self.after(80, self.scroll_to_end)

    def note(self, parent, pad, heading, body, color=INK, cap=None):
        tk.Label(parent, text=heading, font=self.ui_small_bold, bg=WHITE, fg=GRAY,
                 anchor="w").pack(fill="x", pady=(10, 0))
        self.wrapped(parent, pad, cap=cap, text=body, font=self.serif, bg=WHITE,
                     fg=color).pack(fill="x")

    def show_feedback(self, question, letter):
        right = letter == question.answer
        color = GREEN if right else RED
        box = tk.Frame(self.feedback_host, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        box.pack(fill="x")
        tk.Frame(box, bg=color, width=5).pack(side="left", fill="y")
        inner = tk.Frame(box, bg=WHITE)
        inner.pack(side="left", fill="x", expand=True, padx=16, pady=12)
        tk.Label(inner, text="Correct" if right else "Incorrect", font=self.ui_bold, bg=WHITE,
                 fg=color, anchor="w").pack(fill="x")
        if not right:
            pad = BODY_PAD + 5 + 32 + 4
            self.note(inner, pad, "Why your choice is wrong", question.wrong[letter])
            self.note(inner, pad, "Correct answer",
                      f"{question.answer}. {question.options[question.answer]}", GREEN)
            self.note(inner, pad, "Explanation", question.why)

    def scroll_to_end(self):
        self.scroll_job = None
        if self.scroller is not None and self.scroller.winfo_exists():
            self.scroller.canvas.yview_moveto(1.0)

    def go_to(self, index):
        if self.mode == "quiz" and 0 <= index < len(self.pool):
            self.index = index
            self.show_quiz()

    def next_question(self):
        if self.mode != "quiz":
            return
        if self.index < len(self.pool) - 1:
            self.go_to(self.index + 1)
        else:
            self.finish()

    def confirm_exit(self):
        if messagebox.askyesno("Exit quiz", "Leave this quiz? Your answers will be lost."):
            self.show_start()

    def finish(self):
        left = len(self.pool) - len(self.answers)
        if left:
            noun = "question is" if left == 1 else "questions are"
            if not messagebox.askyesno("Finish quiz", f"{left} {noun} unanswered. Finish anyway?"):
                return
        self.end_time = time.monotonic()
        self.show_results()

    def toggle_directions(self):
        if self.overlay_name == "directions":
            self.close_overlay()
            return
        self.close_overlay()
        panel = tk.Frame(self.stage, bg=WHITE, highlightbackground=INK, highlightthickness=1)
        body = tk.Frame(panel, bg=WHITE)
        body.pack(padx=22, pady=18)
        tk.Label(body, text="Directions", font=self.ui_bold, bg=WHITE, fg=INK).pack(anchor="w")
        tk.Label(body, text=DIRECTIONS, font=self.serif, bg=WHITE, fg=INK, justify="left",
                 wraplength=460).pack(anchor="w", pady=(8, 0))
        self.update_idletasks()
        panel.place(x=28, y=self.header.winfo_height() + 2)
        panel.lift()
        self.overlay = panel
        self.overlay_name = "directions"

    def legend_icon(self, parent, kind):
        icon = tk.Canvas(parent, width=22, height=22, bg=WHITE, highlightthickness=0)
        if kind == "current":
            icon.create_polygon(5, 4, 17, 4, 11, 14, fill=INK)
        elif kind == "unanswered":
            icon.create_rectangle(3, 3, 19, 19, outline=BLUE, dash=(3, 3), width=2)
        else:
            icon.create_polygon(6, 2, 16, 2, 16, 18, 11, 14, 6, 18, fill=RED, outline=RED)
        return icon

    def nav_cell(self, parent, index):
        cell = tk.Canvas(parent, width=40, height=46, bg=WHITE, highlightthickness=0, cursor="hand2")
        if index in self.answers:
            cell.create_rectangle(4, 10, 36, 42, fill=BLUE, outline=BLUE)
            cell.create_text(20, 26, text=str(index + 1), font=self.ui_bold, fill=WHITE)
        else:
            cell.create_rectangle(4, 10, 36, 42, outline=BLUE, dash=(3, 3), width=2)
            cell.create_text(20, 26, text=str(index + 1), font=self.ui_bold, fill=BLUE)
        if index == self.index:
            cell.create_polygon(14, 0, 26, 0, 20, 8, fill=INK)
        if index in self.marked:
            cell.create_polygon(28, 2, 38, 2, 38, 16, 33, 12, 28, 16, fill=RED, outline=RED)
        cell.bind("<Button-1>", lambda _e: self.go_to(index))
        return cell

    def toggle_nav(self):
        if self.overlay_name == "nav":
            self.close_overlay()
            return
        self.close_overlay()
        total = len(self.pool)
        panel = tk.Frame(self.stage, bg=WHITE, highlightbackground=INK, highlightthickness=1)
        body = tk.Frame(panel, bg=WHITE)
        body.pack(padx=24, pady=16)
        top = tk.Frame(body, bg=WHITE)
        top.pack(fill="x")
        tk.Label(top, text="Question list", font=self.ui_bold, bg=WHITE, fg=INK).pack(side="left")
        close = tk.Label(top, text="Close", font=self.ui_link, bg=WHITE, fg=GRAY, cursor="hand2")
        close.pack(side="right")
        close.bind("<Button-1>", lambda _e: self.close_overlay())
        tk.Frame(body, bg=LINE, height=1).pack(fill="x", pady=8)
        legend = tk.Frame(body, bg=WHITE)
        legend.pack(anchor="w")
        for kind, text in (("current", "Current"), ("unanswered", "Unanswered"),
                           ("review", "For Review")):
            self.legend_icon(legend, kind).pack(side="left")
            tk.Label(legend, text=text, font=self.ui_small, bg=WHITE, fg=INK).pack(
                side="left", padx=(2, 16))
        grid = tk.Frame(body, bg=WHITE)
        grid.pack(pady=(10, 4))
        for i in range(total):
            self.nav_cell(grid, i).grid(row=i // 10, column=i % 10, padx=2, pady=1)
        Pill(body, "Finish quiz", self.finish, self.pill, padx=30, pady=8).pack(pady=(12, 0))
        self.update_idletasks()
        panel.place(relx=0.5, rely=1.0, y=-(self.footer.winfo_height() + 6), anchor="s")
        panel.lift()
        self.overlay = panel
        self.overlay_name = "nav"

    def grade(self, pct):
        if pct == 100:
            return "Well done.", GREEN
        if pct >= 90:
            return "Excellent.", GREEN
        if pct >= 75:
            return "Good work.", GREEN
        if pct >= 50:
            return "Review needed.", AMBER
        return "Don't even try anymore.", RED

    def show_results(self):
        self.mode = "results"
        self.clear()
        total = len(self.pool)
        correct = sum(1 for i, x in enumerate(self.pool) if self.answers.get(i) == x.answer)
        self.missed_idx = [i for i, x in enumerate(self.pool) if self.answers.get(i) != x.answer]
        pct = round(100 * correct / total) if total else 0
        message, color = self.grade(pct)

        bar = self.make_header()
        tk.Label(bar, text="Results", font=self.ui_bold, bg=WHITE, fg=INK).grid(
            row=0, column=0, sticky="w")

        fbar = self.make_footer()
        buttons = tk.Frame(fbar, bg=WHITE)
        buttons.grid(row=0, column=2, sticky="e")
        if self.missed_idx:
            Pill(buttons, f"Retry missed ({len(self.missed_idx)})", self.retry_missed, self.pill,
                 padx=22, pady=8).pack(side="right")
        Pill(buttons, "New quiz", self.show_start, self.pill, fill=WHITE, fg=INK, hover="#ececec",
             outline=INK, padx=22, pady=8).pack(side="right", padx=(0, 10))
        Pill(buttons, "Exit", self.destroy, self.pill, fill=WHITE, fg=INK, hover="#ececec",
             outline=INK, padx=22, pady=8).pack(side="right", padx=(0, 10))

        area = self.make_scroller()
        page = tk.Frame(area.inner, bg=WHITE)
        page.pack(pady=34)
        cap = 700
        tk.Frame(page, bg=WHITE, width=cap + 20, height=1).pack()

        tk.Label(page, text="Your score", font=self.ui_small_bold, bg=WHITE, fg=GRAY).pack(anchor="w")
        tk.Label(page, text=f"{correct} of {total} correct", font=self.serif_score, bg=WHITE,
                 fg=INK).pack(anchor="w")
        tk.Label(page, text=f"{pct}%   |   Time {self.clock()}", font=self.ui, bg=WHITE,
                 fg=GRAY).pack(anchor="w", pady=(2, 0))
        tk.Label(page, text=message, font=self.serif, bg=WHITE, fg=color).pack(anchor="w", pady=(6, 0))

        if not self.missed_idx:
            tk.Frame(page, bg=INK, height=2).pack(fill="x", pady=(20, 14))
            tk.Label(page, text="No missed questions. Nothing to review.", font=self.serif,
                     bg=WHITE, fg=GRAY).pack(anchor="w")
            return

        tk.Frame(page, bg=INK, height=2).pack(fill="x", pady=(20, 8))
        tk.Label(page, text=f"Questions to review ({len(self.missed_idx)})", font=self.ui_bold,
                 bg=WHITE, fg=INK).pack(anchor="w", pady=(4, 0))
        for i in self.missed_idx:
            question = self.pool[i]
            letter = self.answers.get(i)
            tk.Frame(page, bg=LINE, height=1).pack(fill="x", pady=(16, 0))
            head = tk.Frame(page, bg=WHITE)
            head.pack(fill="x", pady=(12, 4))
            tk.Label(head, text=f"Question {i + 1}", font=self.ui_bold, bg=WHITE, fg=INK).pack(
                side="left")
            tk.Label(head, text=question.topic, font=self.ui_small, bg=WHITE, fg=GRAY).pack(
                side="left", padx=10)
            self.wrapped(page, 0, cap=cap, text=question.text, font=self.serif_bold, bg=WHITE,
                         fg=INK).pack(fill="x")
            mine = "No answer" if letter is None else f"{letter}. {question.options[letter]}"
            self.note(page, 0, "Your answer", mine, RED, cap=cap)
            self.note(page, 0, "Correct answer",
                      f"{question.answer}. {question.options[question.answer]}", GREEN, cap=cap)
            self.note(page, 0, "Explanation", question.why, cap=cap)

    def retry_missed(self):
        self.begin([self.pool[i] for i in self.missed_idx])


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()


if __name__ == "__main__":
    main()