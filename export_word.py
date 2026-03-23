# forms/loaiphong.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, ActionButton
from config import COLORS, FONTS

class LoaiPhongFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="🏷️  LOẠI PHÒNG", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=330)
        form.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1,weight=1)

        tk.Label(form, text="THÔNG TIN LOẠI PHÒNG", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,15),sticky='w',padx=10)
        self.e_ma  = make_entry_row(form,"Mã Loại *",1)
        self.e_ten = make_entry_row(form,"Tên Loại *",3)
        self.e_gio = make_entry_row(form,"Giá/Giờ (VNĐ)",5)
        self.e_ngay= make_entry_row(form,"Giá/Ngày (VNĐ) *",7)
        self.e_scc = make_entry_row(form,"Sức Chứa",9)
        self.e_tn  = make_entry_row(form,"Tiện Nghi",11)

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=14,column=0,columnspan=2,pady=20,padx=10)
        ActionButton(btn,"➕ Thêm",self._add,'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",self._update,'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",self._delete,'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",self._clear,'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0,column=1,sticky='nsew')
        right.rowconfigure(0,weight=1); right.columnconfigure(0,weight=1)
        cols=['Mã LP','Tên Loại','Giá/Giờ','Giá/Ngày','Sức Chứa','Tiện Nghi']
        widths=[80,160,100,120,80,280]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._sel)

    def _load(self):
        self.data = self.db.get_data('loaiphong')
        self.tree.delete(*self.tree.get_children())
        for i,r in enumerate(self.data):
            self.tree.insert('','end',values=r,tags=('e' if i%2==0 else 'o',))
        self.tree.tag_configure('e',background=COLORS['table_row'])
        self.tree.tag_configure('o',background=COLORS['table_alt'])

    def _sel(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            for f,val in zip([self.e_ma,self.e_ten,self.e_gio,self.e_ngay,self.e_scc,self.e_tn], v):
                f.delete(0,'end'); f.insert(0, str(val) if val else '')
            self.selected_ma = v[0]

    def _vals(self):
        return (self.e_ma.get().strip(), self.e_ten.get().strip(),
                self.e_gio.get().strip() or '0',
                self.e_ngay.get().strip(),
                self.e_scc.get().strip() or '2',
                self.e_tn.get().strip())

    def _add(self):
        v = self._vals()
        if not v[0] or not v[1] or not v[3]:
            messagebox.showwarning("Lỗi","Nhập đủ thông tin bắt buộc!"); return
        try:
            self.db.add_record('loaiphong', v); self._load(); self._clear()
            messagebox.showinfo("OK",f"✅ Đã thêm {v[1]} vào Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma:
            messagebox.showwarning("Lỗi","Chọn loại phòng cần sửa!"); return
        try:
            self.db.update_record('loaiphong', None, self._vals()); self._load()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma:
            messagebox.showwarning("Lỗi","Chọn loại phòng cần xóa!"); return
        if messagebox.askyesno("XN",f"Xóa loại phòng '{self.selected_ma}'?"):
            try:
                self.db.delete_record('loaiphong', self.selected_ma)
                self._load(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for e in [self.e_ma,self.e_ten,self.e_gio,self.e_ngay,self.e_scc,self.e_tn]:
            e.delete(0,'end')
