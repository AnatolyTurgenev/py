# ============================================================
# HỆ THỐNG QUẢN LÝ PHÒNG KHÁCH SẠN
# Python + Oracle Database
# ============================================================

## CẤU TRÚC DỰ ÁN

```
hotel_management/
├── main.py                  # ← CHẠY FILE NÀY
├── config.py                # Cấu hình DB & theme màu sắc
├── requirements.txt         # Danh sách thư viện
│
├── db/
│   ├── __init__.py
│   ├── database.py          # Kết nối Oracle
│   └── oracle_schema.sql    # Script tạo CSDL Oracle
│
├── forms/
│   ├── __init__.py
│   ├── base_form.py         # Component dùng chung (Treeview, Entry...)
│   ├── dashboard.py         # Form tổng quan (trang chủ)
│   ├── khachhang.py         # Form Quản Lý Khách Hàng
│   ├── phong.py             # Form Quản Lý Phòng
│   ├── loaiphong.py         # Form Quản Lý Loại Phòng
│   ├── nhanvien.py          # Form Quản Lý Nhân Viên
│   ├── dichvu.py            # Form Quản Lý Dịch Vụ
│   ├── datphong.py          # Form Đặt Phòng / Check-In
│   ├── hoadon.py            # Form Hóa Đơn / Check-Out
│   └── baocao.py            # Form Báo Cáo
│
└── reports/
    ├── __init__.py
    ├── export_excel.py      # Xuất báo cáo Excel (5 sheet)
    └── export_word.py       # Xuất báo cáo Word (đầy đủ)
```

---

## BƯỚC 1 — CÀI ĐẶT THƯ VIỆN

```bash
pip install oracledb openpyxl python-docx
```

---

## BƯỚC 2 — TẠO CSDL ORACLE

### Đăng nhập Oracle với quyền DBA:
```sql
sqlplus sys/password@localhost:1521/XEPDB1 as sysdba
```

### Tạo user và cấp quyền:
```sql
CREATE USER hotel_user IDENTIFIED BY hotel_pass;
GRANT CONNECT, RESOURCE, DBA TO hotel_user;
```

### Chạy script tạo bảng:
```bash
sqlplus hotel_user/hotel_pass@localhost:1521/XEPDB1 @db/oracle_schema.sql
```

---

## BƯỚC 3 — CẤU HÌNH KẾT NỐI

Mở file `config.py` và sửa thông tin kết nối:

```python
DB_CONFIG = {
    'user':     'hotel_user',           # Username Oracle
    'password': 'hotel_pass',           # Password Oracle
    'dsn':      'localhost:1521/XEPDB1' # Host:Port/ServiceName
}
```

**Các DSN phổ biến:**
- `localhost:1521/XEPDB1`   (Oracle XE 21c)
- `localhost:1521/ORCL`     (Oracle Enterprise)
- `localhost:1521/XE`       (Oracle XE 18c)

---

## BƯỚC 4 — CHẠY CHƯƠNG TRÌNH

```bash
cd hotel_management
python main.py
```

### Tài khoản đăng nhập mặc định:
| Tên đăng nhập | Mật khẩu | Vai trò  |
|---------------|----------|----------|
| admin         | admin123 | Admin    |
| nhanvien1     | nv123    | Nhân Viên|
| quanly1       | ql123    | Quản Lý  |

---

## CHỨC NĂNG HỆ THỐNG

### 📋 Menu Danh Mục
- **Loại Phòng** — Quản lý các loại phòng và giá
- **Quản Lý Phòng** — Danh sách phòng, tình trạng
- **Khách Hàng** — CRUD thông tin khách hàng
- **Nhân Viên** — CRUD thông tin nhân viên
- **Dịch Vụ** — Danh mục dịch vụ đi kèm

### 🏨 Menu Nghiệp Vụ
- **Đặt Phòng** — Tạo đặt phòng, check-in
- **Check-In** — Ghi nhận khách đến
- **Check-Out** — Trả phòng, lập hóa đơn
- **Hóa Đơn** — Quản lý thanh toán

### 📈 Menu Báo Cáo
- **Doanh Thu Tháng** — Thống kê thu nhập
- **Tình Trạng Phòng** — Sơ đồ phòng trống/bận
- **Xuất Excel** — Báo cáo 5 sheet chi tiết
- **Xuất Word** — Báo cáo đầy đủ định dạng

---

## LƯU Ý KHI CHƯA CÓ ORACLE

Chương trình tự động dùng **Mock Database** (dữ liệu mẫu trong RAM)
khi không kết nối được Oracle. Mọi chức năng vẫn hoạt động bình thường
để demo. Khi có Oracle, chỉ cần sửa `config.py` là đủ.

---

## YÊU CẦU HỆ THỐNG

- Python 3.8+
- Oracle Database 12c+ (hoặc Oracle XE miễn phí)
- Windows / Linux / macOS
- Oracle Instant Client (nếu dùng oracledb thin mode không cần)

---

*© 2024 — Hệ Thống Quản Lý Golden Star Hotel*
