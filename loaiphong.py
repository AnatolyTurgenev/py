# forms/phong.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, make_combo_row, ActionButton
from config import COLORS, FONTS

class PhongFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load_data()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="🛏️  QUẢN LÝ PHÒNG", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=320)
        form.grid(row=0, column=0, sticky='nsew', padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1, weight=1)

        tk.Label(form, text="THÔNG TIN PHÒNG", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,15),sticky='w',padx=10)

        self.e_ma   = make_entry_row(form, "Mã Phòng *", 1)
        self.e_ten  = make_entry_row(form, "Tên Phòng *", 3)
        self.e_tang = make_entry_row(form, "Tầng", 5)

        lp_list = [f"{r[0]} - {r[1]}" for r in self.db.get_data('loaiphong')]
        self.cb_loai = make_combo_row(form, "Loại Phòng *", 7, lp_list)
        self.cb_tt   = make_combo_row(form, "Trạng Thái",   9,
                                      ['Trong','Da Dat','Dang Dung','Bao Tri'])
        self.cb_tt.set('Trong')

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=12, column=0, columnspan=2, pady=20, padx=10)
        ActionButton(btn,"➕ Thêm",  self._add,    'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",   self._update, 'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",  self._delete, 'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",   self._clear,  'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0, column=1, sticky='nsew')
        right.rowconfigure(0, weight=1); right.columnconfigure(0, weight=1)
        cols = ['Mã Phòng','Tên Phòng','Tầng','Mã LP','Loại Phòng','Trạng Thái']
        widths = [80,120,60,80,180,120]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

    def _load_data(self):
        self.data = self.db.get_data('phong')
        self.tree.delete(*self.tree.get_children())
        sc = {'Trong':'green','Dang Dung':'red','Da Dat':'yellow','Bao Tri':'gray'}
        for i,r in enumerate(self.data):
            tag = sc.get(r[5], 'e' if i%2==0 else 'o')
            self.tree.insert('','end',values=r,tags=(tag,))
        self.tree.tag_configure('green', background='#1a3a1a', foreground=COLORS['success'])
        self.tree.tag_configure('red',   background='#3a1010', foreground=COLORS['danger'])
        self.tree.tag_configure('yellow',background='#3a3010', foreground=COLORS['warning'])
        self.tree.tag_configure('gray',  background=COLORS['table_alt'], foreground=COLORS['text_dim'])
        self.tree.tag_configure('e', background=COLORS['table_row'])
        self.tree.tag_configure('o', background=COLORS['table_alt'])

    def _on_select(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            self.e_ma.delete(0,'end');  self.e_ma.insert(0,v[0])
            self.e_ten.delete(0,'end'); self.e_ten.insert(0,v[1])
            self.e_tang.delete(0,'end');self.e_tang.insert(0,v[2])
            self.cb_loai.set(f"{v[3]} - {v[4]}")
            self.cb_tt.set(v[5])
            self.selected_ma = v[0]

    def _get_vals(self):
        lp_raw = self.cb_loai.get()
        ma_lp = lp_raw.split(' - ')[0] if ' - ' in lp_raw else lp_raw
        ten_lp = lp_raw.split(' - ')[1] if ' - ' in lp_raw else ''
        return (self.e_ma.get().strip(), self.e_ten.get().strip(),
                self.e_tang.get().strip() or '1',
                ma_lp, ten_lp, self.cb_tt.get() or 'Trong')

    def _add(self):
        v = self._get_vals()
        if not v[0] or not v[1] or not v[3]:
            messagebox.showwarning("Lỗi","Nhập Mã Phòng, Tên và chọn Loại Phòng!"); return
        try:
            self.db.add_record('phong', v)
            self._load_data(); self._clear()
            messagebox.showinfo("OK", f"✅ Đã thêm {v[1]} vào Oracle!")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma:
            messagebox.showwarning("Lỗi","Chọn phòng cần sửa!"); return
        try:
            self.db.update_record('phong', None, self._get_vals())
            self._load_data()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma:
            messagebox.showwarning("Lỗi","Chọn phòng cần xóa!"); return
        if messagebox.askyesno("Xác nhận", f"Xóa phòng '{self.selected_ma}'?"):
            try:
                self.db.delete_record('phong', self.selected_ma)
                self._load_data(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for e in [self.e_ma, self.e_ten, self.e_tang]: e.delete(0,'end')
        self.cb_loai.set(''); self.cb_tt.set('Trong')
