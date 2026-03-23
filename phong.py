# forms/nhanvien.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, make_combo_row, ActionButton
from config import COLORS, FONTS

class NhanVienFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="👔  QUẢN LÝ NHÂN VIÊN", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=330)
        form.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1,weight=1)

        tk.Label(form, text="THÔNG TIN NHÂN VIÊN", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,15),sticky='w',padx=10)
        self.e_ma    = make_entry_row(form,"Mã NV *",1)
        self.e_hoten = make_entry_row(form,"Họ & Tên *",3)
        self.cb_gt   = make_combo_row(form,"Giới Tính",5,['Nam','Nữ'])
        self.e_ngay  = make_entry_row(form,"Ngày Sinh",7)
        self.e_cmnd  = make_entry_row(form,"CMND",9)
        self.e_dc    = make_entry_row(form,"Địa Chỉ",11)
        self.e_dt    = make_entry_row(form,"Điện Thoại",13)
        self.e_email = make_entry_row(form,"Email",15)
        self.cb_cv   = make_combo_row(form,"Chức Vụ",17,
                                      ['Quan Ly','Le Tan','Bao Ve','Phuc Vu','Ke Toan'])

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=20,column=0,columnspan=2,pady=20,padx=10)
        ActionButton(btn,"➕ Thêm",self._add,'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",self._update,'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",self._delete,'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",self._clear,'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0,column=1,sticky='nsew')
        right.rowconfigure(0,weight=1); right.columnconfigure(0,weight=1)
        cols=['Mã NV','Họ & Tên','Giới Tính','Ngày Sinh','CMND','Địa Chỉ','Điện Thoại','Email','Chức Vụ']
        widths=[80,150,75,90,110,140,110,150,100]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._sel)

    def _load(self):
        self.data = self.db.get_data('nhanvien')
        self.tree.delete(*self.tree.get_children())
        for i,r in enumerate(self.data):
            self.tree.insert('','end',values=r,tags=('e' if i%2==0 else 'o',))
        self.tree.tag_configure('e',background=COLORS['table_row'])
        self.tree.tag_configure('o',background=COLORS['table_alt'])

    def _sel(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            for f,val in zip([self.e_ma,self.e_hoten,self.cb_gt,self.e_ngay,
                               self.e_cmnd,self.e_dc,self.e_dt,self.e_email,self.cb_cv], v):
                if hasattr(f,'set'): f.set(str(val))
                else: f.delete(0,'end'); f.insert(0,str(val) if val else '')
            self.selected_ma = v[0]

    def _vals(self):
        return (self.e_ma.get().strip(), self.e_hoten.get().strip(),
                self.cb_gt.get(), self.e_ngay.get().strip(),
                self.e_cmnd.get().strip(), self.e_dc.get().strip(),
                self.e_dt.get().strip(), self.e_email.get().strip(),
                self.cb_cv.get())

    def _add(self):
        v = self._vals()
        if not v[0] or not v[1]: messagebox.showwarning("Lỗi","Nhập Mã NV và Họ Tên!"); return
        try:
            self.db.add_record('nhanvien', v); self._load(); self._clear()
            messagebox.showinfo("OK",f"✅ Đã thêm {v[1]} vào Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn nhân viên!"); return
        try:
            self.db.update_record('nhanvien', None, self._vals()); self._load()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn nhân viên!"); return
        if messagebox.askyesno("XN",f"Xóa nhân viên '{self.selected_ma}'?"):
            try:
                self.db.delete_record('nhanvien', self.selected_ma)
                self._load(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for e in [self.e_ma,self.e_hoten,self.e_ngay,self.e_cmnd,self.e_dc,self.e_dt,self.e_email]:
            e.delete(0,'end')
        self.cb_gt.set(''); self.cb_cv.set('')
