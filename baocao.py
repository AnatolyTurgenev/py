# forms/datphong.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, make_combo_row, ActionButton
from config import COLORS, FONTS
import datetime

class DatPhongFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="📅  ĐẶT PHÒNG / CHECK-IN", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=360)
        form.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1,weight=1)

        tk.Label(form, text="THÔNG TIN ĐẶT PHÒNG", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,12),sticky='w',padx=10)

        self.e_ma = make_entry_row(form,"Mã ĐP *",1)

        kh_list = [f"{r[0]} - {r[1]}" for r in self.db.get_data('khachhang')]
        self.cb_kh = make_combo_row(form,"Khách Hàng *",3, kh_list)

        phong_list = [f"{r[0]} - {r[1]}" for r in self.db.get_data('phong')
                      if r[5] in ('Trong','Da Dat')]
        self.cb_phong = make_combo_row(form,"Phòng *",5, phong_list)

        nv_list = [f"{r[0]} - {r[1]}" for r in self.db.get_data('nhanvien')]
        self.cb_nv = make_combo_row(form,"Nhân Viên",7, nv_list)

        today = datetime.date.today().strftime('%d/%m/%Y')
        self.e_nhan = make_entry_row(form,"Ngày Nhận * (dd/mm/yyyy)",9)
        self.e_nhan.insert(0, today)
        self.e_tra  = make_entry_row(form,"Ngày Trả * (dd/mm/yyyy)",11)
        self.e_sn   = make_entry_row(form,"Số Người",13)
        self.e_sn.insert(0,'1')
        self.cb_tt  = make_combo_row(form,"Trạng Thái",15,
                                     ['Da Dat','Dang O','Da Tra','Huy'])
        self.cb_tt.set('Da Dat')

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=18,column=0,columnspan=2,pady=20,padx=10)
        ActionButton(btn,"➕ Thêm",self._add,'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",self._update,'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",self._delete,'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",self._clear,'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0,column=1,sticky='nsew')
        right.rowconfigure(0,weight=1); right.columnconfigure(0,weight=1)
        cols=['Mã ĐP','Mã KH','Tên KH','Mã Phòng','Tên Phòng',
              'NV','Ngày Đặt','Ngày Nhận','Ngày Trả','SN','Trạng Thái']
        widths=[80,70,140,80,110,130,90,90,90,50,100]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._sel)

    def _load(self):
        self.data = self.db.get_data('datphong')
        self.tree.delete(*self.tree.get_children())
        sc = {'Dang O':'green','Da Dat':'yellow','Da Tra':'gray','Huy':'red'}
        for i,r in enumerate(self.data):
            tag = sc.get(r[-1], 'e' if i%2==0 else 'o')
            self.tree.insert('','end',values=r,tags=(tag,))
        self.tree.tag_configure('green', background='#1a3a1a', foreground=COLORS['success'])
        self.tree.tag_configure('yellow',background='#3a3010', foreground=COLORS['warning'])
        self.tree.tag_configure('gray',  background=COLORS['table_alt'], foreground=COLORS['text_dim'])
        self.tree.tag_configure('red',   background='#3a1010', foreground=COLORS['danger'])
        self.tree.tag_configure('e', background=COLORS['table_row'])
        self.tree.tag_configure('o', background=COLORS['table_alt'])

    def _sel(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            self.e_ma.delete(0,'end');  self.e_ma.insert(0,v[0])
            self.cb_kh.set(f"{v[1]} - {v[2]}")
            self.cb_phong.set(f"{v[3]} - {v[4]}")
            self.cb_nv.set(v[5] if v[5] else '')
            self.e_nhan.delete(0,'end'); self.e_nhan.insert(0,v[7])
            self.e_tra.delete(0,'end');  self.e_tra.insert(0,v[8])
            self.e_sn.delete(0,'end');   self.e_sn.insert(0,v[9])
            self.cb_tt.set(v[10])
            self.selected_ma = v[0]

    def _vals(self):
        kh = self.cb_kh.get().split(' - ',1)
        ph = self.cb_phong.get().split(' - ',1)
        nv = self.cb_nv.get().split(' - ',1)
        return (self.e_ma.get().strip(),
                kh[0] if kh else '', kh[1] if len(kh)>1 else '',
                ph[0] if ph else '', ph[1] if len(ph)>1 else '',
                nv[1] if len(nv)>1 else '',   # TenNV để lookup MaNV
                '',                             # NgayDat (SYSDATE)
                self.e_nhan.get().strip(),
                self.e_tra.get().strip(),
                self.e_sn.get().strip() or '1',
                self.cb_tt.get() or 'Da Dat')

    def _add(self):
        v = self._vals()
        if not v[0] or not v[1] or not v[3]:
            messagebox.showwarning("Lỗi","Nhập Mã ĐP, chọn Khách Hàng và Phòng!"); return
        if not v[7] or not v[8]:
            messagebox.showwarning("Lỗi","Nhập Ngày Nhận và Ngày Trả!"); return
        try:
            self.db.add_record('datphong', v)
            self._load(); self._clear()
            messagebox.showinfo("OK","✅ Đã đặt phòng thành công! (Lưu vào Oracle)")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn đặt phòng!"); return
        try:
            self.db.update_record('datphong', None, self._vals())
            self._load()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn đặt phòng!"); return
        if messagebox.askyesno("XN",f"Hủy đặt phòng '{self.selected_ma}'?"):
            try:
                self.db.delete_record('datphong', self.selected_ma)
                self._load(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        self.e_ma.delete(0,'end')
        self.e_nhan.delete(0,'end')
        self.e_nhan.insert(0, datetime.date.today().strftime('%d/%m/%Y'))
        self.e_tra.delete(0,'end')
        self.e_sn.delete(0,'end'); self.e_sn.insert(0,'1')
        self.cb_kh.set(''); self.cb_phong.set('')
        self.cb_nv.set(''); self.cb_tt.set('Da Dat')
