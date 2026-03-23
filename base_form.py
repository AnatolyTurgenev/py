# forms/khachhang.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import (make_styled_treeview, make_entry_row,
                              make_combo_row, ActionButton)
from config import COLORS, FONTS


class KhachHangFrame(tk.Frame):
    def __init__(self, parent, db):
        C = COLORS
        super().__init__(parent, bg=C['bg'])
        self.db = db
        self.all_data = []
        self.selected_ma = None   # Lưu MÃ thay vì index
        self._build()
        self._load_data()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="👥  QUẢN LÝ KHÁCH HÀNG",
                 font=('Segoe UI', 15, 'bold'), bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        form_panel = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=340)
        form_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        form_panel.pack_propagate(False)
        form_panel.columnconfigure(1, weight=1)

        tk.Label(form_panel, text="THÔNG TIN KHÁCH HÀNG",
                 font=FONTS['header'], bg=C['card'], fg=C['accent']).grid(
                 row=0, column=0, columnspan=2, pady=(0,15), sticky='w', padx=10)

        self.e_makh   = make_entry_row(form_panel, "Mã KH *",      1)
        self.e_hoten  = make_entry_row(form_panel, "Họ & Tên *",   3)
        self.cb_gt    = make_combo_row(form_panel, "Giới Tính",    5, ['Nam','Nữ','Khác'])
        self.e_ngay   = make_entry_row(form_panel, "Ngày Sinh",    7)
        self.e_cmnd   = make_entry_row(form_panel, "CMND/CCCD",    9)
        self.e_qt     = make_entry_row(form_panel, "Quốc Tịch",    11)
        self.e_dc     = make_entry_row(form_panel, "Địa Chỉ",      13)
        self.e_dt     = make_entry_row(form_panel, "Điện Thoại",   15)
        self.e_email  = make_entry_row(form_panel, "Email",        17)
        self.e_gc     = make_entry_row(form_panel, "Ghi Chú",      19)
        self.e_qt.insert(0, 'Viet Nam')

        btn_frame = tk.Frame(form_panel, bg=C['card'])
        btn_frame.grid(row=22, column=0, columnspan=2, pady=20, padx=10)
        ActionButton(btn_frame, "➕ Thêm",    self._add,    'success').pack(side='left', padx=4)
        ActionButton(btn_frame, "✏️ Sửa",    self._update, 'info').pack(side='left', padx=4)
        ActionButton(btn_frame, "🗑️ Xóa",   self._delete, 'danger').pack(side='left', padx=4)
        ActionButton(btn_frame, "🔄 Làm Mới", self._clear,  'warning').pack(side='left', padx=4)

        right_panel = tk.Frame(body, bg=C['bg'])
        right_panel.grid(row=0, column=1, sticky='nsew')
        right_panel.rowconfigure(1, weight=1)
        right_panel.columnconfigure(0, weight=1)

        search_frame = tk.Frame(right_panel, bg=C['card'], pady=10, padx=15)
        search_frame.grid(row=0, column=0, sticky='ew', pady=(0,8))
        tk.Label(search_frame, text="🔍", font=('Segoe UI', 13),
                 bg=C['card'], fg=C['accent']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *a: self._filter())
        tk.Entry(search_frame, textvariable=self.search_var,
                 font=FONTS['normal'], bg=C['entry_bg'], fg=C['text'],
                 insertbackground=C['accent'], relief='flat', bd=0,
                 width=40).pack(side='left', ipady=7, ipadx=10, padx=8)
        tk.Label(search_frame, text="Tìm theo tên, SĐT, CMND...",
                 font=FONTS['small'], bg=C['card'], fg=C['text_dim']).pack(side='left')

        cols = ['Mã KH','Họ & Tên','Giới Tính','Ngày Sinh','CMND',
                'Quốc Tịch','Địa Chỉ','Điện Thoại','Email','Ghi Chú']
        widths = [70,160,70,90,110,90,150,110,160,120]
        tree_frame = tk.Frame(right_panel, bg=C['bg'])
        tree_frame.grid(row=1, column=0, sticky='nsew')
        self.tree = make_styled_treeview(tree_frame, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

        self.lbl_count = tk.Label(right_panel, text="", font=FONTS['small'],
                                   bg=C['bg'], fg=C['text_dim'])
        self.lbl_count.grid(row=2, column=0, sticky='e', pady=5)

    def _load_data(self):
        self.all_data = self.db.get_data('khachhang')
        self._refresh_tree(self.all_data)

    def _refresh_tree(self, data):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(data):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', 'end', values=row, tags=(tag,))
        self.tree.tag_configure('even', background=COLORS['table_row'])
        self.tree.tag_configure('odd',  background=COLORS['table_alt'])
        self.lbl_count.config(text=f"Tổng: {len(data)} khách hàng")

    def _filter(self):
        kw = self.search_var.get().lower()
        filtered = [r for r in self.all_data
                    if any(kw in str(v).lower() for v in r)] if kw else self.all_data
        self._refresh_tree(filtered)

    def _on_select(self, event):
        sel = self.tree.selection()
        if sel:
            vals = self.tree.item(sel[0], 'values')
            fields = [self.e_makh, self.e_hoten, self.cb_gt, self.e_ngay,
                      self.e_cmnd, self.e_qt, self.e_dc, self.e_dt,
                      self.e_email, self.e_gc]
            for f, v in zip(fields, vals):
                if hasattr(f, 'set'): f.set(str(v))
                else: f.delete(0,'end'); f.insert(0, str(v) if v else '')
            self.selected_ma = vals[0]  # Lưu MÃ KH

    def _get_form_values(self):
        return (self.e_makh.get().strip(), self.e_hoten.get().strip(),
                self.cb_gt.get(), self.e_ngay.get().strip(),
                self.e_cmnd.get().strip(), self.e_qt.get().strip(),
                self.e_dc.get().strip(), self.e_dt.get().strip(),
                self.e_email.get().strip(), self.e_gc.get().strip())

    def _add(self):
        vals = self._get_form_values()
        if not vals[0] or not vals[1]:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã KH và Họ Tên!")
            return
        try:
            self.db.add_record('khachhang', vals)
            self._load_data()
            self._clear()
            messagebox.showinfo("Thành công", f"✅ Đã thêm khách hàng: {vals[1]}\n(Đã lưu vào Oracle)")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn khách hàng cần sửa!")
            return
        vals = self._get_form_values()
        try:
            self.db.update_record('khachhang', None, vals)
            self._load_data()
            messagebox.showinfo("Thành công", "✅ Đã cập nhật! (Đã lưu vào Oracle)")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn khách hàng cần xóa!")
            return
        name = self.e_hoten.get()
        if messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc muốn xóa:\n'{name}'?"):
            try:
                self.db.delete_record('khachhang', self.selected_ma)
                self._load_data()
                self._clear()
                messagebox.showinfo("Thành công", "✅ Đã xóa! (Đã xóa khỏi Oracle)")
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for f in [self.e_makh, self.e_hoten, self.e_ngay, self.e_cmnd,
                  self.e_dc, self.e_dt, self.e_email, self.e_gc]:
            f.delete(0, 'end')
        self.e_qt.delete(0,'end'); self.e_qt.insert(0,'Viet Nam')
        self.cb_gt.set('')
