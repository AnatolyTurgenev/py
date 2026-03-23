# main.py
# Form đăng nhập & khởi động ứng dụng

import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from config import COLORS, FONTS, APP_CONFIG

# ─── Mock DB (thay bằng Database thật khi có Oracle) ──────────────────────────
class MockDB:
    """Dùng khi chưa có Oracle - chứa dữ liệu mẫu trong bộ nhớ"""
    def __init__(self):
        self._users = {
            'admin': ('admin123', 'Admin', 'TK001'),
            'nhanvien1': ('nv123', 'NhanVien', 'TK002'),
            'quanly1': ('ql123', 'QuanLy', 'TK003'),
        }
        self._data = {
            'khachhang': [
                ('KH001','Nguyễn Thị Mai','Nữ','15/06/1985','123456789','Việt Nam','Hà Nội','0901234567','mai@email.com','Bình thường'),
                ('KH002','Trần Văn Hùng','Nam','20/11/1978','987654321','Việt Nam','HCM','0912345678','hung@email.com','Bình thường'),
                ('KH003','Lê Thị Hoa','Nữ','25/03/1990','456789123','Việt Nam','Đà Nẵng','0923456789','hoa@email.com','VIP'),
                ('KH004','Phạm Văn Long','Nam','10/08/1982','789123456','Việt Nam','Hải Phòng','0934567890','long@email.com','Bình thường'),
            ],
            'loaiphong': [
                ('LP001','Phòng Đơn Standard',50000,300000,1,'WiFi, TV, Điều hòa'),
                ('LP002','Phòng Đôi Standard',80000,500000,2,'WiFi, TV, Điều hòa, Minibar'),
                ('LP003','Phòng Deluxe',120000,800000,2,'WiFi, TV 55", Bồn tắm'),
                ('LP004','Suite',200000,1500000,4,'WiFi, TV 65", Bồn tắm, Phòng khách'),
                ('LP005','Phòng Gia Đình',150000,1000000,4,'WiFi, TV, 2 phòng ngủ'),
            ],
            'phong': [
                ('P101','Phòng 101',1,'LP001','Phòng Đơn Standard','Trống'),
                ('P102','Phòng 102',1,'LP001','Phòng Đơn Standard','Trống'),
                ('P201','Phòng 201',2,'LP002','Phòng Đôi Standard','Trống'),
                ('P202','Phòng 202',2,'LP002','Phòng Đôi Standard','Đang Dùng'),
                ('P301','Phòng 301',3,'LP003','Phòng Deluxe','Trống'),
                ('P302','Phòng 302',3,'LP003','Phòng Deluxe','Đã Đặt'),
                ('P401','Phòng 401',4,'LP004','Suite','Trống'),
                ('P501','Phòng 501',5,'LP005','Phòng Gia Đình','Trống'),
            ],
            'nhanvien': [
                ('NV001','Nguyễn Văn An','Nam','15/05/1990','012345678','Hà Nội','0912345678','an@hotel.com','Quản Lý'),
                ('NV002','Trần Thị Bình','Nữ','20/08/1995','098765432','HCM','0987654321','binh@hotel.com','Lễ Tân'),
                ('NV003','Lê Văn Cường','Nam','10/03/1992','011223344','Đà Nẵng','0911223344','cuong@hotel.com','Lễ Tân'),
            ],
            'dichvu': [
                ('DV001','Bữa Sáng','Ăn Uống',85000,'Người','Buffet sáng','Hoạt động'),
                ('DV002','Bữa Trưa','Ăn Uống',150000,'Người','Set menu trưa','Hoạt động'),
                ('DV003','Bữa Tối','Ăn Uống',200000,'Người','Set menu tối','Hoạt động'),
                ('DV004','Giặt Ủi','Tiện Ích',50000,'Kg','Giặt ủi','Hoạt động'),
                ('DV005','Spa & Massage','Thư Giãn',350000,'Lần','Massage 60 phút','Hoạt động'),
                ('DV006','Đưa Đón Sân Bay','Di Chuyển',200000,'Lượt','Xe đưa đón','Hoạt động'),
            ],
            'datphong': [
                ('DP001','KH002','Trần Văn Hùng','P202','Phòng 202','NV002','10/03/2025','13/03/2025',3,2,'Đang Ở'),
                ('DP002','KH003','Lê Thị Hoa','P302','Phòng 302','NV002','12/03/2025','17/03/2025',5,2,'Đã Đặt'),
                ('DP003','KH001','Nguyễn Thị Mai','P401','Phòng 401','NV002','05/03/2025','07/03/2025',2,2,'Đã Trả'),
            ],
            'hoadon': [
                ('HD001','DP001','Trần Văn Hùng','Phòng 202','10/03/2025',1500000,250000,0,1750000,'Tiền Mặt','Chưa TT'),
                ('HD002','DP003','Nguyễn Thị Mai','Phòng 401','07/03/2025',3000000,500000,5,3325000,'Chuyển Khoản','Đã TT'),
            ],
        }

    def check_login(self, username, password):
        if username in self._users:
            pwd, role, tk_id = self._users[username]
            if pwd == password:
                return {'MaTK': tk_id, 'TenDangNhap': username, 'VaiTro': role}
        return None

    def get_data(self, table):
        return self._data.get(table, [])

    def add_record(self, table, record):
        if table in self._data:
            self._data[table].append(record)
            return True
        return False

    def delete_record(self, table, index):
        if table in self._data and 0 <= index < len(self._data[table]):
            self._data[table].pop(index)
            return True
        return False

    def update_record(self, table, index, record):
        if table in self._data and 0 <= index < len(self._data[table]):
            self._data[table][index] = record
            return True
        return False


# Khởi tạo DB (dùng Mock, thay bằng Database() khi có Oracle)
try:
    from db.database import Database
    db = Database.get_instance()
    USE_MOCK = False
    print("✅ Dùng Oracle Database")
except Exception as e:
    print(f"⚠️  Oracle chưa sẵn sàng ({e}), dùng Mock DB")
    db = MockDB()
    USE_MOCK = True


# ─── FORM ĐĂNG NHẬP ───────────────────────────────────────────────────────────
class LoginForm(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Đăng Nhập - " + APP_CONFIG['hotel_name'])
        self.geometry("480x600")
        self.configure(bg=COLORS['bg'])
        self.resizable(False, False)
        self._center()
        self._build_ui()
        self.bind('<Return>', lambda e: self._do_login())

    def _center(self):
        self.update_idletasks()
        w, h = 480, 600
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        C = COLORS
        # Top decorative bar
        top_bar = tk.Frame(self, bg=C['accent'], height=4)
        top_bar.pack(fill='x')

        # Main card
        card = tk.Frame(self, bg=C['card'], padx=50, pady=40)
        card.pack(fill='both', expand=True, padx=40, pady=40)

        # Logo / Hotel name
        tk.Label(card, text="✦", font=('Segoe UI', 32), bg=C['card'], fg=C['accent']).pack(pady=(0,5))
        tk.Label(card, text=APP_CONFIG['hotel_name'], font=('Segoe UI', 18, 'bold'),
                 bg=C['card'], fg=C['accent']).pack()
        tk.Label(card, text="HỆ THỐNG QUẢN LÝ", font=('Segoe UI', 11),
                 bg=C['card'], fg=C['text_dim']).pack(pady=(2,30))

        # Separator
        sep = tk.Frame(card, bg=C['accent'], height=1)
        sep.pack(fill='x', pady=(0,25))

        # Username
        tk.Label(card, text="TÊN ĐĂNG NHẬP", font=('Segoe UI', 9, 'bold'),
                 bg=C['card'], fg=C['text_dim'], anchor='w').pack(fill='x')
        self.entry_user = tk.Entry(card, font=('Segoe UI', 12), bg=C['entry_bg'],
                                    fg=C['text'], insertbackground=C['accent'],
                                    relief='flat', bd=0)
        self.entry_user.pack(fill='x', ipady=10, pady=(4,16))
        tk.Frame(card, bg=C['accent'], height=1).pack(fill='x', pady=(0,20))

        # Password
        tk.Label(card, text="MẬT KHẨU", font=('Segoe UI', 9, 'bold'),
                 bg=C['card'], fg=C['text_dim'], anchor='w').pack(fill='x')
        self.entry_pass = tk.Entry(card, font=('Segoe UI', 12), bg=C['entry_bg'],
                                    fg=C['text'], insertbackground=C['accent'],
                                    show='•', relief='flat', bd=0)
        self.entry_pass.pack(fill='x', ipady=10, pady=(4,4))
        tk.Frame(card, bg=C['accent'], height=1).pack(fill='x', pady=(0,30))

        # Login button
        btn = tk.Button(card, text="ĐĂNG NHẬP", command=self._do_login,
                        font=('Segoe UI', 11, 'bold'), bg=C['accent'], fg=C['primary'],
                        relief='flat', cursor='hand2', activebackground=C['accent_light'],
                        activeforeground=C['primary'], padx=20, pady=12)
        btn.pack(fill='x')

        # Hint
        hint = tk.Label(card, text="Demo: admin / admin123", font=('Segoe UI', 9),
                        bg=C['card'], fg=C['text_dim'])
        hint.pack(pady=(15,0))

        # Footer
        tk.Label(self, text=f"© 2024 {APP_CONFIG['hotel_name']}  •  v{APP_CONFIG['version']}",
                 font=('Segoe UI', 8), bg=C['bg'], fg=C['text_dim']).pack(pady=5)

        self.entry_user.insert(0, 'admin')
        self.entry_pass.insert(0, 'admin123')
        self.entry_user.focus()

    def _do_login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tên đăng nhập và mật khẩu!")
            return

        user = db.check_login(username, password)
        if user:
            self.destroy()
            app = MainApp(user, db)
            app.mainloop()
        else:
            messagebox.showerror("Đăng nhập thất bại", "Tên đăng nhập hoặc mật khẩu không đúng!")
            self.entry_pass.delete(0, 'end')
            self.entry_pass.focus()


# ─── MAIN APPLICATION ─────────────────────────────────────────────────────────
class MainApp(tk.Tk):
    def __init__(self, user, db):
        super().__init__()
        self.user = user
        self.db = db
        self.title(f"{APP_CONFIG['hotel_name']}  —  {user['TenDangNhap']} ({user['VaiTro']})")
        self.geometry("1280x780")
        self.configure(bg=COLORS['bg'])
        self.state('zoomed')
        self._build_menu()
        self._build_ui()
        self._show_dashboard()

    def _build_menu(self):
        C = COLORS
        menubar = tk.Menu(self, bg=C['secondary'], fg=C['text'],
                          activebackground=C['accent'], activeforeground=C['primary'],
                          relief='flat', font=('Segoe UI', 10))

        # ── DANH MỤC ──
        m_danhmuc = tk.Menu(menubar, tearoff=0, bg=C['secondary'], fg=C['text'],
                            activebackground=C['accent'], activeforeground=C['primary'])
        m_danhmuc.add_command(label="🏷️  Loại Phòng",    command=lambda: self._open_form('loaiphong'))
        m_danhmuc.add_command(label="🛏️  Quản Lý Phòng", command=lambda: self._open_form('phong'))
        m_danhmuc.add_command(label="👥  Khách Hàng",    command=lambda: self._open_form('khachhang'))
        m_danhmuc.add_command(label="👔  Nhân Viên",     command=lambda: self._open_form('nhanvien'))
        m_danhmuc.add_command(label="🛎️  Dịch Vụ",      command=lambda: self._open_form('dichvu'))
        menubar.add_cascade(label="  📋 Danh Mục  ", menu=m_danhmuc)

        # ── NGHIỆP VỤ ──
        m_nghiepvu = tk.Menu(menubar, tearoff=0, bg=C['secondary'], fg=C['text'],
                             activebackground=C['accent'], activeforeground=C['primary'])
        m_nghiepvu.add_command(label="📅  Đặt Phòng",   command=lambda: self._open_form('datphong'))
        m_nghiepvu.add_command(label="🔑  Check-In",    command=self._checkin)
        m_nghiepvu.add_command(label="🚪  Check-Out",   command=self._checkout)
        m_nghiepvu.add_separator()
        m_nghiepvu.add_command(label="🧾  Hóa Đơn",    command=lambda: self._open_form('hoadon'))
        menubar.add_cascade(label="  🏨 Nghiệp Vụ  ", menu=m_nghiepvu)

        # ── BÁO CÁO ──
        m_baocao = tk.Menu(menubar, tearoff=0, bg=C['secondary'], fg=C['text'],
                           activebackground=C['accent'], activeforeground=C['primary'])
        m_baocao.add_command(label="📊  Doanh Thu Tháng",  command=lambda: self._open_form('baocao_doanhthu'))
        m_baocao.add_command(label="🏠  Tình Trạng Phòng", command=lambda: self._open_form('baocao_phong'))
        m_baocao.add_separator()
        m_baocao.add_command(label="📥  Xuất Excel",   command=self._export_excel)
        m_baocao.add_command(label="📄  Xuất Word",    command=self._export_word)
        menubar.add_cascade(label="  📈 Báo Cáo  ", menu=m_baocao)

        # ── TÀI KHOẢN ──
        m_tk = tk.Menu(menubar, tearoff=0, bg=C['secondary'], fg=C['text'],
                       activebackground=C['accent'], activeforeground=C['primary'])
        m_tk.add_command(label="🔑  Đổi Mật Khẩu", command=self._change_password)
        m_tk.add_separator()
        m_tk.add_command(label="🚪  Đăng Xuất",    command=self._logout)
        menubar.add_cascade(label=f"  👤 {self.user['TenDangNhap']}  ", menu=m_tk)

        self.config(menu=menubar)

    def _build_ui(self):
        C = COLORS
        # Top bar
        topbar = tk.Frame(self, bg=C['secondary'], height=50)
        topbar.pack(fill='x')
        topbar.pack_propagate(False)

        tk.Label(topbar, text="✦ " + APP_CONFIG['hotel_name'],
                 font=('Segoe UI', 14, 'bold'), bg=C['secondary'],
                 fg=C['accent']).pack(side='left', padx=20, pady=10)

        self.lbl_status = tk.Label(topbar, text=f"🟢  Đã kết nối  |  Vai trò: {self.user['VaiTro']}",
                                    font=('Segoe UI', 9), bg=C['secondary'], fg=C['text_dim'])
        self.lbl_status.pack(side='right', padx=20)

        # Content area
        self.content = tk.Frame(self, bg=C['bg'])
        self.content.pack(fill='both', expand=True)

        # Status bar
        statusbar = tk.Frame(self, bg=C['secondary'], height=26)
        statusbar.pack(fill='x', side='bottom')
        statusbar.pack_propagate(False)
        tk.Label(statusbar, text=f"  {APP_CONFIG['hotel_address']}  •  {APP_CONFIG['hotel_phone']}",
                 font=('Segoe UI', 8), bg=C['secondary'], fg=C['text_dim']).pack(side='left')

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_dashboard(self):
        from forms.dashboard import DashboardFrame
        self._clear_content()
        DashboardFrame(self.content, self.db, self.user).pack(fill='both', expand=True)

    def _open_form(self, form_name):
        self._clear_content()
        if form_name == 'khachhang':
            from forms.khachhang import KhachHangFrame
            KhachHangFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'loaiphong':
            from forms.loaiphong import LoaiPhongFrame
            LoaiPhongFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'phong':
            from forms.phong import PhongFrame
            PhongFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'nhanvien':
            from forms.nhanvien import NhanVienFrame
            NhanVienFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'dichvu':
            from forms.dichvu import DichVuFrame
            DichVuFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'datphong':
            from forms.datphong import DatPhongFrame
            DatPhongFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name == 'hoadon':
            from forms.hoadon import HoaDonFrame
            HoaDonFrame(self.content, self.db).pack(fill='both', expand=True)
        elif form_name in ('baocao_doanhthu', 'baocao_phong'):
            from forms.baocao import BaoCaoFrame
            BaoCaoFrame(self.content, self.db, form_name).pack(fill='both', expand=True)

    def _checkin(self):
        messagebox.showinfo("Check-In", "Mở form Check-In đặt phòng đang chờ...")
        self._open_form('datphong')

    def _checkout(self):
        messagebox.showinfo("Check-Out", "Mở form hóa đơn để thanh toán...")
        self._open_form('hoadon')

    def _change_password(self):
        messagebox.showinfo("Đổi Mật Khẩu", "Chức năng đổi mật khẩu\n(Kết nối Oracle để dùng đầy đủ)")

    def _export_excel(self):
        from reports.export_excel import export_bao_cao_excel
        export_bao_cao_excel(self.db)

    def _export_word(self):
        from reports.export_word import export_bao_cao_word
        export_bao_cao_word(self.db)

    def _logout(self):
        if messagebox.askyesno("Đăng Xuất", "Bạn có chắc muốn đăng xuất?"):
            self.destroy()
            login = LoginForm()
            login.mainloop()


if __name__ == '__main__':
    app = LoginForm()
    app.mainloop()
