# forms/hoadon.py
import tkinter as tk
from tkinter import messagebox
from forms.base_form import make_styled_treeview, make_entry_row, make_combo_row, ActionButton
from config import COLORS, FONTS
import datetime

class HoaDonFrame(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db; self.selected_ma = None
        self._build(); self._load()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        tk.Label(hdr, text="🧾  QUẢN LÝ HÓA ĐƠN", font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)
        tk.Label(hdr, text="Dữ liệu lưu trực tiếp vào Oracle",
                 font=FONTS['small'], bg=C['secondary'], fg=C['accent']).pack(side='left')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=15, pady=10)
        body.columnconfigure(1, weight=1); body.rowconfigure(0, weight=1)

        form = tk.Frame(body, bg=C['card'], padx=10, pady=15, width=360)
        form.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        form.pack_propagate(False); form.columnconfigure(1,weight=1)

        tk.Label(form, text="THÔNG TIN HÓA ĐƠN", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).grid(row=0,column=0,columnspan=2,pady=(0,12),sticky='w',padx=10)

        self.e_mahd = make_entry_row(form,"Mã HD *",1)

        dp_list = [f"{r[0]} - {r[2]}" for r in self.db.get_data('datphong')]
        self.cb_dp  = make_combo_row(form,"Đặt Phòng *",3, dp_list)

        self.e_tienphong = make_entry_row(form,"Tiền Phòng (VNĐ)",5)
        self.e_tiendv    = make_entry_row(form,"Tiền Dịch Vụ",7)
        self.e_giamgia   = make_entry_row(form,"Giảm Giá (%)",9)
        self.e_giamgia.insert(0,'0')
        self.e_tongtien  = make_entry_row(form,"Tổng Tiền",11)

        ActionButton(form,"🧮 Tính Tiền Tự Động",self._calc,'info').grid(
            row=13,column=0,columnspan=2,pady=8,padx=10,sticky='ew')

        self.cb_pttt = make_combo_row(form,"Phương Thức TT",15,
                                      ['Tien Mat','Chuyen Khoan','The Tin Dung','Vi Dien Tu'])
        self.cb_pttt.set('Tien Mat')
        self.cb_tt   = make_combo_row(form,"Trạng Thái",17,['Chua TT','Da TT','Huy'])
        self.cb_tt.set('Chua TT')
        self.e_gc    = make_entry_row(form,"Ghi Chú",19)

        btn = tk.Frame(form, bg=C['card'])
        btn.grid(row=22,column=0,columnspan=2,pady=15,padx=10)
        ActionButton(btn,"➕ Thêm",self._add,'success').pack(side='left',padx=3)
        ActionButton(btn,"✏️ Sửa",self._update,'info').pack(side='left',padx=3)
        ActionButton(btn,"🗑️ Xóa",self._delete,'danger').pack(side='left',padx=3)
        ActionButton(btn,"🔄 Mới",self._clear,'warning').pack(side='left',padx=3)

        right = tk.Frame(body, bg=C['bg'])
        right.grid(row=0,column=1,sticky='nsew')
        right.rowconfigure(0,weight=1); right.columnconfigure(0,weight=1)
        cols=['Mã HD','Mã ĐP','Tên KH','Phòng','Ngày Lập',
              'Tiền Phòng','Tiền DV','Giảm %','Tổng Tiền','PT TT','Trạng Thái']
        widths=[80,80,130,100,90,110,100,70,120,110,90]
        self.tree = make_styled_treeview(right, cols, widths)
        self.tree.bind('<<TreeviewSelect>>', self._sel)

    def _calc(self):
        try:
            tp  = float(str(self.e_tienphong.get()).replace(',','') or 0)
            tdv = float(str(self.e_tiendv.get()).replace(',','') or 0)
            gg  = float(str(self.e_giamgia.get()).replace(',','') or 0)
            total = (tp + tdv) * (1 - gg/100)
            self.e_tongtien.delete(0,'end')
            self.e_tongtien.insert(0, f"{total:,.0f}")
        except: messagebox.showerror("Lỗi","Giá trị không hợp lệ!")

    def _load(self):
        self.data = self.db.get_data('hoadon')
        self.tree.delete(*self.tree.get_children())
        for i,r in enumerate(self.data):
            tag = 'paid' if r[-1]=='Da TT' else ('e' if i%2==0 else 'o')
            self.tree.insert('','end',values=r,tags=(tag,))
        self.tree.tag_configure('paid',background='#1a3a1a',foreground=COLORS['success'])
        self.tree.tag_configure('e',background=COLORS['table_row'])
        self.tree.tag_configure('o',background=COLORS['table_alt'])

    def _sel(self, e):
        sel = self.tree.selection()
        if sel:
            v = self.tree.item(sel[0],'values')
            self.e_mahd.delete(0,'end'); self.e_mahd.insert(0,v[0])
            self.cb_dp.set(f"{v[1]} - {v[2]}")
            for e_,val in zip([self.e_tienphong,self.e_tiendv,self.e_giamgia,self.e_tongtien],
                               [v[5],v[6],v[7],v[8]]):
                e_.delete(0,'end'); e_.insert(0,str(val))
            self.cb_pttt.set(v[9]); self.cb_tt.set(v[10])
            self.selected_ma = v[0]

    def _vals(self):
        dp = self.cb_dp.get().split(' - ',1)
        # Lấy thông tin KH và Phòng từ đặt phòng
        ma_dp = dp[0] if dp else ''
        ten_kh = ''; ten_phong = ''
        for row in self.db.get_data('datphong'):
            if row[0] == ma_dp:
                ten_kh = row[2]; ten_phong = row[4]; break
        return (self.e_mahd.get().strip(), ma_dp, ten_kh, ten_phong,
                datetime.date.today().strftime('%d/%m/%Y'),
                self.e_tienphong.get().strip() or '0',
                self.e_tiendv.get().strip() or '0',
                self.e_giamgia.get().strip() or '0',
                self.e_tongtien.get().strip() or '0',
                self.cb_pttt.get() or 'Tien Mat',
                self.cb_tt.get() or 'Chua TT')

    def _add(self):
        v = self._vals()
        if not v[0] or not v[1]: messagebox.showwarning("Lỗi","Nhập Mã HD và chọn Đặt Phòng!"); return
        try:
            self.db.add_record('hoadon', v); self._load(); self._clear()
            messagebox.showinfo("OK","✅ Đã tạo hóa đơn! (Lưu vào Oracle)")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _update(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn hóa đơn!"); return
        try:
            self.db.update_record('hoadon', None, self._vals()); self._load()
            messagebox.showinfo("OK","✅ Đã cập nhật Oracle!")
        except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _delete(self):
        if not self.selected_ma: messagebox.showwarning("Lỗi","Chọn hóa đơn!"); return
        if messagebox.askyesno("XN",f"Xóa hóa đơn '{self.selected_ma}'?"):
            try:
                self.db.delete_record('hoadon', self.selected_ma)
                self._load(); self._clear()
                messagebox.showinfo("OK","✅ Đã xóa khỏi Oracle!")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    def _clear(self):
        self.selected_ma = None
        for e in [self.e_mahd,self.e_tienphong,self.e_tiendv,self.e_tongtien,self.e_gc]:
            e.delete(0,'end')
        self.e_giamgia.delete(0,'end'); self.e_giamgia.insert(0,'0')
        self.cb_dp.set(''); self.cb_pttt.set('Tien Mat'); self.cb_tt.set('Chua TT')
