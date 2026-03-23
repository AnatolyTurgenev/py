# forms/dichvu.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, make_combo_row, ActionButton
from config import COLORS, FONTS

class DichVuFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="🛎️  QUẢN LÝ DỊCH VỤ", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=320)
        form.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1,weight=1)

        tk.Label(form, text="THÔNG TIN DỊCH VỤ", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,15),sticky='w',padx=10)
        self.e_ma   = make_entry_row(form,"Mã DV *",1)
        self.e_ten  = make_entry_row(form,"Tên DV *",3)
        self.cb_loai= make_combo_row(form,"Loại DV",5,
                                     ['An Uong','Tien Ich','Thu Gian','Di Chuyen','Khac'])
        self.e_gia  = make_entry_row(form,"Đơn Giá (VNĐ) *",7)
        self.e_dv   = make_entry_row(form,"Đơn Vị",9)
        self.e_mo   = make_entry_row(form,"Mô Tả",11)
        self.cb_tt  = make_combo_row(form,"Trạng Thái",13,['Hoat dong','Ngung'])
        self.cb_tt.set('Hoat dong')

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=16,column=0,columnspan=2,pady=20,padx=10)
        ActionButton(btn,"➕ Thêm",self._add,'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",self._update,'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",self._delete,'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",self._clear,'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0,column=1,sticky='nsew')
        right.rowconfigure(0,weight=1); right.columnconfigure(0,weight=1)
        cols=['Mã DV','Tên Dịch Vụ','Loại DV','Đơn Giá','Đơn Vị','Mô Tả','Trạng Thái']
        widths=[80,160,110,110,80,180,110]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._sel)

    def _load(self):
        self.data = self.db.get_data('dichvu')
        self.tree.delete(*self.tree.get_children())
        for i,r in enumerate(self.data):
            self.tree.insert('','end',values=r,tags=('e' if i%2==0 else 'o',))
        self.tree.tag_configure('e',background=COLORS['table_row'])
        self.tree.tag_configure('o',background=COLORS['table_alt'])

    def _sel(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            for f,val in zip([self.e_ma,self.e_ten,self.cb_loai,self.e_gia,self.e_dv,self.e_mo,self.cb_tt], v):
                if hasattr(f,'set'): f.set(str(val))
                else: f.delete(0,'end'); f.insert(0,str(val) if val else '')
            self.selected_ma = v[0]

    def _vals(self):
        return (self.e_ma.get().strip(), self.e_ten.get().strip(),
                self.cb_loai.get(), self.e_gia.get().strip(),
                self.e_dv.get().strip(), self.e_mo.get().strip(),
                self.cb_tt.get() or 'Hoat dong')

    def _add(self):
        v = self._vals()
        if not v[0] or not v[1] or not v[3]: messagebox.showwarning("Lỗi","Nhập đủ thông tin!"); return
        try:
            self.db.add_record('dichvu', v); self._load(); self._clear()
            messagebox.showinfo("OK",f"✅ Đã thêm {v[1]} vào Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn dịch vụ!"); return
        try:
            self.db.update_record('dichvu', None, self._vals()); self._load()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn dịch vụ!"); return
        if messagebox.askyesno("XN",f"Xóa dịch vụ '{self.selected_ma}'?"):
            try:
                self.db.delete_record('dichvu', self.selected_ma)
                self._load(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for e in [self.e_ma,self.e_ten,self.e_gia,self.e_dv,self.e_mo]: e.delete(0,'end')
        self.cb_loai.set(''); self.cb_tt.set('Hoat dong')
