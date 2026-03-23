# forms/dashboard.py
import tkinter as tk
from config import COLORS, FONTS, APP_CONFIG


class StatCard(tk.Frame):
    def __init__(self, parent, icon, label, value, color, sub=""):
        C = COLORS
        super().__init__(parent, bg=C['card'], padx=20, pady=18, cursor='hand2')
        # Top colored bar
        tk.Frame(self, bg=color, height=3).pack(fill='x')
        tk.Label(self, text=icon, font=('Segoe UI', 28),
                 bg=C['card'], fg=color).pack(anchor='w', pady=(10,0))
        tk.Label(self, text=value, font=('Segoe UI', 30, 'bold'),
                 bg=C['card'], fg=C['text']).pack(anchor='w')
        tk.Label(self, text=label, font=FONTS['bold'],
                 bg=C['card'], fg=C['text_dim']).pack(anchor='w')
        if sub:
            tk.Label(self, text=sub, font=FONTS['small'],
                     bg=C['card'], fg=color).pack(anchor='w', pady=(4,0))


class DashboardFrame(tk.Frame):
    def __init__(self, parent, db, user):
        C = COLORS
        super().__init__(parent, bg=C['bg'])
        self.db = db
        self.user = user
        self._build()

    def _build(self):
        C = COLORS

        # Header
        hdr = tk.Frame(self, bg=C['secondary'], pady=18)
        hdr.pack(fill='x')
        tk.Label(hdr, text="✦  TỔNG QUAN HỆ THỐNG",
                 font=('Segoe UI', 16, 'bold'), bg=C['secondary'], fg=C['accent']).pack(side='left', padx=30)
        import datetime
        now = datetime.datetime.now()
        tk.Label(hdr, text=f"📅  {now.strftime('%A, %d/%m/%Y  %H:%M')}",
                 font=FONTS['normal'], bg=C['secondary'], fg=C['text_dim']).pack(side='right', padx=30)

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=30, pady=20)

        # Welcome
        welcome = tk.Frame(body, bg=C['card'], padx=24, pady=16)
        welcome.pack(fill='x', pady=(0, 20))
        tk.Label(welcome, text=f"Chào mừng, {self.user['TenDangNhap'].upper()} 👋",
                 font=('Segoe UI', 14, 'bold'), bg=C['card'], fg=C['accent']).pack(anchor='w')
        tk.Label(welcome, text=f"Vai trò: {self.user['VaiTro']}  —  {APP_CONFIG['hotel_name']}  —  {APP_CONFIG['hotel_address']}",
                 font=FONTS['normal'], bg=C['card'], fg=C['text_dim']).pack(anchor='w', pady=(4,0))

        # Stats grid
        stats_frame = tk.Frame(body, bg=C['bg'])
        stats_frame.pack(fill='x', pady=(0, 20))
        stats_frame.columnconfigure((0,1,2,3), weight=1)

        phong_data = self.db.get_data('phong')
        khach_data = self.db.get_data('khachhang')
        datphong_data = self.db.get_data('datphong')
        hoadon_data = self.db.get_data('hoadon')

        phong_trong = sum(1 for p in phong_data if p[5] == 'Trống')
        phong_dung = sum(1 for p in phong_data if p[5] == 'Đang Dùng')
        phong_dat = sum(1 for p in phong_data if p[5] == 'Đã Đặt')

        cards = [
            ("🏠", "Tổng Số Phòng", str(len(phong_data)), C['accent'], f"Trống: {phong_trong}  |  Đang dùng: {phong_dung}"),
            ("👥", "Khách Hàng", str(len(khach_data)), C['info'], "Đã đăng ký"),
            ("📅", "Đặt Phòng", str(len(datphong_data)), C['success'], f"Đang ở: {phong_dung}  |  Chờ: {phong_dat}"),
            ("🧾", "Hóa Đơn", str(len(hoadon_data)), C['warning'], "Tháng này"),
        ]
        for i, (icon, label, val, color, sub) in enumerate(cards):
            card = StatCard(stats_frame, icon, label, val, color, sub)
            card.grid(row=0, column=i, sticky='nsew', padx=8)

        # Quick status table
        mid = tk.Frame(body, bg=C['bg'])
        mid.pack(fill='both', expand=True)
        mid.columnconfigure(0, weight=1)
        mid.columnconfigure(1, weight=1)

        # Phòng status
        left = tk.Frame(mid, bg=C['card'], padx=15, pady=15)
        left.grid(row=0, column=0, sticky='nsew', padx=(0,10))
        tk.Label(left, text="🛏️  TÌNH TRẠNG PHÒNG", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).pack(anchor='w', pady=(0,12))

        for p in phong_data[:8]:
            row_f = tk.Frame(left, bg=C['table_row'], pady=6)
            row_f.pack(fill='x', pady=2)
            status_colors = {'Trống': C['success'], 'Đang Dùng': C['danger'],
                             'Đã Đặt': C['warning'], 'Bảo Trì': C['text_dim']}
            sc = status_colors.get(p[5], C['text_dim'])
            tk.Label(row_f, text=f"  {p[1]}", font=FONTS['bold'],
                     bg=C['table_row'], fg=C['text'], width=12, anchor='w').pack(side='left')
            tk.Label(row_f, text=p[4], font=FONTS['small'],
                     bg=C['table_row'], fg=C['text_dim']).pack(side='left', padx=8)
            tk.Label(row_f, text=f"● {p[5]}", font=FONTS['bold'],
                     bg=C['table_row'], fg=sc).pack(side='right', padx=10)

        # Đặt phòng gần đây
        right = tk.Frame(mid, bg=C['card'], padx=15, pady=15)
        right.grid(row=0, column=1, sticky='nsew', padx=(10,0))
        tk.Label(right, text="📅  ĐẶT PHÒNG GẦN ĐÂY", font=FONTS['header'],
                 bg=C['card'], fg=C['accent']).pack(anchor='w', pady=(0,12))

        cols = ['Mã ĐP', 'Khách Hàng', 'Phòng', 'Ngày Nhận', 'Ngày Trả', 'Trạng Thái']
        hdr_f = tk.Frame(right, bg=C['accent'])
        hdr_f.pack(fill='x', pady=(0,4))
        for c in cols:
            tk.Label(hdr_f, text=c, font=('Segoe UI', 9, 'bold'),
                     bg=C['accent'], fg=C['primary'], padx=8, pady=5).pack(side='left', expand=True)

        for dp in datphong_data:
            row_f = tk.Frame(right, bg=C['table_row'])
            row_f.pack(fill='x', pady=2)
            vals = [dp[0], dp[2][:14], dp[4], dp[7], dp[8], dp[10]]
            sc_map = {'Đang Ở': C['success'], 'Đã Đặt': C['warning'], 'Đã Trả': C['text_dim'], 'Hủy': C['danger']}
            for j, v in enumerate(vals):
                color = sc_map.get(v, C['text']) if j == 5 else C['text']
                tk.Label(row_f, text=str(v), font=FONTS['small'],
                         bg=C['table_row'], fg=color, padx=5, pady=6).pack(side='left', expand=True)
