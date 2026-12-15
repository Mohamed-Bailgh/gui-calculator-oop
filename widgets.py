"""Reusable custom Tkinter widgets (looks only, no calculator logic)."""
import tkinter as tk
from tkinter import font as tkfont


def rounded_rectangle(canvas: tk.Canvas, x1, y1, x2, y2, radius, **options):
    """Draw a rectangle with rounded corners on a canvas."""
    points = [x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
              x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
              x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1]
    return canvas.create_polygon(points, smooth=True, **options)


def clock_icon(canvas: tk.Canvas, x, y, color):
    canvas.create_oval(x - 8, y - 8, x + 8, y + 8, outline=color, width=2)
    canvas.create_line(x, y - 5, x, y, x + 4, y + 3, fill=color, width=2,
                       capstyle="round", joinstyle="round")


def keypad_icon(canvas: tk.Canvas, x, y, color):
    for dx in (-6, 0, 6):
        for dy in (-6, 0, 6):
            canvas.create_rectangle(x + dx - 2, y + dy - 2, x + dx + 2,
                                    y + dy + 2, fill=color, outline=color)


class RoundButton(tk.Canvas):
    """A rounded button with hover and pressed colours and an optional icon."""
    ICON_SIZE, GAP = 18, 8

    def __init__(self, parent, text, command, *, colors, font, surface,
                 icon=None, radius=16, width=60, height=48):
        super().__init__(parent, width=width, height=height, bg=surface,
                         highlightthickness=0, borderwidth=0, cursor="hand2",
                         takefocus=0)
        self.__command = command
        self.__colors = colors              # (normal, hover, pressed, text)
        self.__font = font
        self.__radius = radius
        self.__text, self.__icon = text, icon
        self.__hover = self.__down = False
        self.bind("<Configure>", lambda event: self.__draw())
        self.bind("<Enter>", lambda event: self.__set(hover=True))
        self.bind("<Leave>", lambda event: self.__set(hover=False, down=False))
        self.bind("<ButtonPress-1>", lambda event: self.__set(down=True))
        self.bind("<ButtonRelease-1>", self.__released)

    def set_label(self, text, icon=None):
        self.__text, self.__icon = text, icon
        self.__draw()

    def flash(self):
        """Show a short 'pressed' effect (used for keyboard input)."""
        self.__set(down=True)
        self.after(90, lambda: self.__set(down=False))

    # ---------- internals ----------
    def __set(self, hover=None, down=None):
        if hover is not None:
            self.__hover = hover
        if down is not None:
            self.__down = down
        self.__draw()

    def __released(self, event):
        was_down = self.__down
        self.__set(down=False)
        if was_down and self.__hover:
            self.__command()

    def __draw(self):
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if width < 4 or height < 4:
            return
        normal, hover, pressed, text_color = self.__colors
        fill = pressed if self.__down else hover if self.__hover else normal
        rounded_rectangle(self, 1, 1, width - 1, height - 1,
                          min(self.__radius, height // 2),
                          fill=fill, outline=fill)
        text_width = tkfont.Font(font=self.__font).measure(self.__text)
        icon_width = self.ICON_SIZE + self.GAP if self.__icon else 0
        left = (width - text_width - icon_width) / 2
        if self.__icon:
            self.__icon(self, left + self.ICON_SIZE / 2, height / 2,
                        text_color)
        self.create_text(left + icon_width, height / 2, text=self.__text,
                         anchor="w", fill=text_color, font=self.__font)


class Display(tk.Canvas):
    """Rounded card showing the running expression and the main number."""
    MARGIN = 20

    def __init__(self, parent, *, surface, card, text_color, muted_color,
                 error_color, family, radius=20, height=132):
        super().__init__(parent, height=height, bg=surface,
                         highlightthickness=0, borderwidth=0)
        self.__colors = (card, text_color, muted_color, error_color)
        self.__family, self.__radius = family, radius
        self.__measure = tkfont.Font(family=family, size=12)
        self.__value, self.__expression, self.__error = "0", "", False
        self.bind("<Configure>", lambda event: self.__draw())

    def show(self, value: str, expression: str = "", error: bool = False):
        self.__value, self.__expression, self.__error = value, expression, error
        self.__draw()

    def __fit(self, text, start, stop, width):
        """Biggest font size (start..stop) in which the text fits."""
        for size in range(start, stop - 1, -2):
            self.__measure.configure(size=size)
            if self.__measure.measure(text) <= width:
                return size
        return stop

    def __draw(self):
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if width < 10:
            return
        card, text_color, muted_color, error_color = self.__colors
        rounded_rectangle(self, 0, 0, width, height, self.__radius,
                          fill=card, outline=card)
        space = width - 2 * self.MARGIN
        right = width - self.MARGIN
        # running expression: keep its end visible if it is too long
        self.__measure.configure(size=13)
        expression = self.__expression
        if self.__measure.measure(expression) > space:
            while self.__measure.measure("…" + expression) > space:
                expression = expression[1:]
            expression = "…" + expression
        self.create_text(right, 30, text=expression, anchor="e",
                         fill=muted_color, font=(self.__family, 13))
        size = self.__fit(self.__value, 44, 16, space)
        self.create_text(right, height - 38, text=self.__value, anchor="e",
                         fill=error_color if self.__error else text_color,
                         font=(self.__family, size))
