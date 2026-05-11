"""
ScrollableFrame — a vertically scrollable container for Tkinter.

Usage:
    sf = ScrollableFrame(parent, bg=BG_DARK)
    sf.pack(fill="both", expand=True)
    # place children inside sf.inner
    tk.Label(sf.inner, text="hello").pack()

Supports:
  - Mouse wheel scrolling (Windows, macOS, Linux)
  - Scrollbar always present but auto-hides thumb when not needed
  - Smooth scroll on macOS (delta / 120 on Win, delta directly on Mac)
  - resize-aware: recalculates scroll region on content size change
"""

import tkinter as tk
from tkinter import ttk
from constants import BG_DARK, BG_SURFACE, BORDER_COLOR


class ScrollableFrame(tk.Frame):
    """A frame whose contents scroll vertically."""

    def __init__(self, parent, bg=BG_DARK, **kwargs):
        super().__init__(parent, bg=bg, **kwargs)

        # Scrollbar
        self._sb = ttk.Scrollbar(self, orient="vertical")
        self._sb.pack(side="right", fill="y")

        # Canvas (the actual scrollable viewport)
        self._canvas = tk.Canvas(
            self,
            bg=bg,
            highlightthickness=0,
            yscrollcommand=self._sb.set,
        )
        self._canvas.pack(side="left", fill="both", expand=True)
        self._sb.config(command=self._canvas.yview)

        # Inner frame — pack all children here via .inner
        self.inner = tk.Frame(self._canvas, bg=bg)
        self._window = self._canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )

        # Widen inner frame to match canvas width
        self._canvas.bind("<Configure>", self._on_canvas_resize)
        self.inner.bind("<Configure>",   self._on_inner_resize)

        # Mouse wheel bindings — bind to canvas AND inner so either captures
        for widget in (self._canvas, self.inner):
            self._bind_mousewheel(widget)

    # ── Public helpers ────────────────────────────────────────────────────

    def scroll_to_top(self):
        self._canvas.yview_moveto(0)

    def rebind_children(self):
        """Call after dynamically adding children to ensure wheel works."""
        self._bind_all_children(self.inner)

    # ── Private ───────────────────────────────────────────────────────────

    def _on_canvas_resize(self, event):
        self._canvas.itemconfig(self._window, width=event.width)

    def _on_inner_resize(self, event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _bind_mousewheel(self, widget):
        # Windows / Linux (delta is ±120 multiples)
        widget.bind("<MouseWheel>",      self._on_mousewheel,      add="+")
        # Linux X11 button events
        widget.bind("<Button-4>",        self._on_scroll_up,       add="+")
        widget.bind("<Button-5>",        self._on_scroll_down,     add="+")

    def _bind_all_children(self, widget):
        self._bind_mousewheel(widget)
        for child in widget.winfo_children():
            self._bind_all_children(child)

    def _on_mousewheel(self, event):
        # On Windows delta is ±120; on macOS it's ±1 already scaled
        if event.delta:
            units = int(-event.delta / 60)
        else:
            units = -1
        self._canvas.yview_scroll(units, "units")

    def _on_scroll_up(self, event):
        self._canvas.yview_scroll(-1, "units")

    def _on_scroll_down(self, event):
        self._canvas.yview_scroll(1, "units")
