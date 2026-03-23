# forms/baocao.py
import tkinter as tk
from tkinter import ttk
from forms.base_form import make_styled_treeview, ActionButton
from config import COLORS, FONTS, APP_CONFIG


class BaoCaoFrame(tk.Frame):
    def __init__(self, parent, db, report_type):
        super().__init__(parent, bg=COLORS['bg'])
        self.db = db
        self.report_type = report_type
        self._build()

    def _build(self):
        C = COLORS
        hdr = tk.Frame(self, bg=C['secondary'], pady=14)
        hdr.pack(fill='x')
        title = "📊 BÁO CÁO DOANH THU" if self.report_type == 'baocao_doanhthu' else "🏠 TÌNH TRẠNG PHÒNG"
        tk.Label(hdr, text=title, font=('Segoe UI',15,'bold'),
                 bg=C['secondary'], fg=C['accent']).pack(side='left', padx=25)

        # Action buttons
        btn_frame = tk.Frame(hdr, bg=C['secondary'])
        btn_frame.pack(side='right', padx=20)
        from reports.export_excel import export_bao_cao_excel
        from reports.export_word import export_bao_cao_word
        ActionButton(btn_frame,"📥 Xuất Excel",lambda: export_bao_cao_excel(self.db),'success').pack(side='left',padx=5)
        ActionButton(btn_frame,"📄 Xuất Word", lambda: export_bao_cao_word(self.db),'info').pack(side='left',padx=5)

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=20, pady=15)

        if self.report_type == 'baocao_doanhthu':
            self._build_doanhthu(body)
        else:
            self._build_phong(body)

    def _build_doanhthu(self, parent):
        C = COLORS
        hoadon = self.db.get_data('hoadon')
        # Summary cards
        total_hd = len(hoadon)
        total_tt = sum(1 for h in hoadon if h[-1] == 'Đã TT')
        total_revenue = sum(float(str(h[8]).replace(',','')) for h in hoadon if h[-1] == 'Đã TT')

        cards_f = tk.Frame(parent, bg=C['bg'])
        cards_f.pack(fill='x', pady=(0,15))
        for i,(label,val,color) in enumerate([
            ("Tổng Hóa Đơn", str(total_hd), C['accent']),
            ("Đã Thanh Toán", str(total_tt), C['success']),
            ("Doanh Thu (VNĐ)", f"{total_revenue:,.0f}", C['info']),
            ("Tỷ Lệ TT", f"{(total_tt/total_hd*100 if total_hd else 0):.1f}%", C['warning']),
        ]):
            c = tk.Frame(cards_f, bg=C['card'], padx=20, pady=15)
            c.pack(side='left', expand=True, fill='x', padx=8)
            tk.Frame(c, bg=color, height=3).pack(fill='x')
            tk.Label(c, text=val, font=('Segoe UI',22,'bold'), bg=C['card'], fg=color).pack(anchor='w', pady=(8,0))
            tk.Label(c, text=label, font=FONTS['bold'], bg=C['card'], fg=C['text_dim']).pack(anchor='w')

        # Table
        cols=['Mã HD','Mã ĐP','Khách Hàng','Phòng','Ngày','Tiền Phòng','Tiền DV','Giảm','Tổng Tiền','TT TT','Trạng Thái']
        widths=[80,80,130,100,90,110,100,70,120,110,90]
        frame = tk.Frame(parent, bg=C['bg'])
        frame.pack(fill='both', expand=True)
        frame.rowconfigure(0,weight=1); frame.columnconfigure(0,weight=1)
        tree = make_styled_treeview(frame, cols, widths)
        for i,h in enumerate(hoadon):
            tree.insert('','end',values=h,tags=('e' if i%2==0 else 'o',))
        tree.tag_configure('e',background=C['table_row'])
        tree.tag_configure('o',background=C['table_alt'])

    def _build_phong(self, parent):
        C = COLORS
        phong = self.db.get_data('phong')
        # Status summary
        status_count = {}
        for p in phong:
            s = p[5]
            status_count[s] = status_count.get(s, 0) + 1

        cards_f = tk.Frame(parent, bg=C['bg'])
        cards_f.pack(fill='x', pady=(0,15))
        status_info = [
            ('Trống', C['success']), ('Đang Dùng', C['danger']),
            ('Đã Đặt', C['warning']), ('Bảo Trì', C['text_dim'])
        ]
        for label, color in status_info:
            count = status_count.get(label, 0)
            c = tk.Frame(cards_f, bg=C['card'], padx=20, pady=15)
            c.pack(side='left', expand=True, fill='x', padx=8)
            tk.Frame(c, bg=color, height=3).pack(fill='x')
            tk.Label(c, text=str(count), font=('Segoe UI',24,'bold'), bg=C['card'], fg=color).pack(anchor='w', pady=(8,0))
            tk.Label(c, text=f"Phòng {label}", font=FONTS['bold'], bg=C['card'], fg=C['text_dim']).pack(anchor='w')

        # Phong table
        cols=['Mã Phòng','Tên Phòng','Tầng','Mã LP','Loại Phòng','Trạng Thái']
        widths=[90,120,70,80,180,120]
        frame = tk.Frame(parent, bg=C['bg'])
        frame.pack(fill='both', expand=True)
        frame.rowconfigure(0,weight=1); frame.columnconfigure(0,weight=1)
        tree = make_styled_treeview(frame, cols, widths)
        sc = {'Trống': 'green', 'Đang Dùng':'red','Đã Đặt':'yellow','Bảo Trì':'gray'}
        for i,p in enumerate(phong):
            tag = sc.get(p[5], 'e' if i%2==0 else 'o')
            tree.insert('','end',values=p,tags=(tag,))
        tree.tag_configure('green',background='#1a3a1a',foreground=C['success'])
        tree.tag_configure('red',background='#3a1010',foreground=C['danger'])
        tree.tag_configure('yellow',background='#3a3010',foreground=C['warning'])
        tree.tag_configure('gray',background=C['table_alt'],foreground=C['text_dim'])
        tree.tag_configure('e',background=C['table_row'])
        tree.tag_configure('o',background=C['table_alt'])
