# forms/base_form.py
# Form cơ sở với bảng dữ liệu và CRUD

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS


def make_styled_treeview(parent, columns, col_widths=None):
    """Tạo Treeview đẹp với style tùy chỉnh"""
    C = COLORS
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('Hotel.Treeview',
        background=C['table_row'], foreground=C['text'],
        fieldbackground=C['table_row'], rowheight=32,
        font=FONTS['table'], borderwidth=0)
    style.configure('Hotel.Treeview.Heading',
        background=C['accent'], foreground=C['primary'],
        font=FONTS['table_header'], relief='flat', padding=(8,6))
    style.map('Hotel.Treeview',
        background=[('selected', C['accent'])],
        foreground=[('selected', C['primary'])])

    tree = ttk.Treeview(parent, columns=columns, show='headings', style='Hotel.Treeview')
    for i, col in enumerate(columns):
        w = col_widths[i] if col_widths and i < len(col_widths) else 120
        tree.heading(col, text=col, anchor='center')
        tree.column(col, width=w, anchor='center', minwidth=60)

    # Scrollbars
    vsb = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
    hsb = ttk.Scrollbar(parent, orient='horizontal', command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky='nsew')
    vsb.grid(row=0, column=1, sticky='ns')
    hsb.grid(row=1, column=0, sticky='ew')
    parent.grid_rowconfigure(0, weight=1)
    parent.grid_columnconfigure(0, weight=1)

    return tree


def make_entry_row(parent, label, row, col=0, width=30, show=None):
    C = COLORS
    tk.Label(parent, text=label, font=FONTS['bold'],
             bg=C['card'], fg=C['text_dim']).grid(row=row, column=col*2, sticky='w', padx=(10,5), pady=6)
    e = tk.Entry(parent, width=width, font=FONTS['normal'],
                 bg=C['entry_bg'], fg=C['text'], insertbackground=C['accent'],
                 relief='flat', bd=0)
    if show:
        e.config(show=show)
    e.grid(row=row, column=col*2+1, sticky='ew', padx=(0,15), pady=6, ipady=6)
    tk.Frame(parent, bg=C['accent'], height=1).grid(row=row+1, column=col*2+1, sticky='ew', padx=(0,15))
    return e


def make_combo_row(parent, label, row, values, col=0, width=28):
    C = COLORS
    tk.Label(parent, text=label, font=FONTS['bold'],
             bg=C['card'], fg=C['text_dim']).grid(row=row, column=col*2, sticky='w', padx=(10,5), pady=6)
    cb = ttk.Combobox(parent, values=values, width=width, font=FONTS['normal'], state='readonly')
    cb.grid(row=row, column=col*2+1, sticky='ew', padx=(0,15), pady=6)
    return cb


class ActionButton(tk.Button):
    def __init__(self, parent, text, command, color='accent', **kwargs):
        C = COLORS
        colors = {
            'accent': (C['accent'], C['primary']),
            'success': (C['success'], '#fff'),
            'danger': (C['danger'], '#fff'),
            'info': (C['info'], '#fff'),
            'warning': (C['warning'], '#fff'),
        }
        bg, fg = colors.get(color, colors['accent'])
        super().__init__(parent, text=text, command=command,
                         font=FONTS['button'], bg=bg, fg=fg,
                         relief='flat', cursor='hand2', padx=14, pady=8,
                         activebackground=bg, activeforeground=fg, **kwargs)
        self.bind('<Enter>', lambda e: self.config(bg=self._lighten(bg)))
        self.bind('<Leave>', lambda e: self.config(bg=bg))

    def _lighten(self, hex_color):
        h = hex_color.lstrip('#')
        rgb = tuple(min(255, int(h[i:i+2], 16) + 30) for i in (0, 2, 4))
        return '#{:02x}{:02x}{:02x}'.format(*rgb)


class SearchBar(tk.Frame):
    def __init__(self, parent, on_search, placeholder="🔍  Tìm kiếm..."):
        C = COLORS
        super().__init__(parent, bg=C['bg'])
        self.on_search = on_search
        self.entry = tk.Entry(self, font=FONTS['normal'], bg=C['entry_bg'],
                              fg=C['text_dim'], insertbackground=C['accent'],
                              relief='flat', bd=0, width=35)
        self.entry.insert(0, placeholder)
        self.entry.bind('<FocusIn>', self._on_focus)
        self.entry.bind('<FocusOut>', self._on_blur)
        self.entry.bind('<KeyRelease>', lambda e: on_search(self.get_text()))
        self.entry.pack(side='left', ipady=8, ipadx=10)
        self._placeholder = placeholder

    def _on_focus(self, e):
        if self.entry.get() == self._placeholder:
            self.entry.delete(0, 'end')
            self.entry.config(fg=COLORS['text'])

    def _on_blur(self, e):
        if not self.entry.get():
            self.entry.insert(0, self._placeholder)
            self.entry.config(fg=COLORS['text_dim'])

    def get_text(self):
        t = self.entry.get()
        return '' if t == self._placeholder else t
