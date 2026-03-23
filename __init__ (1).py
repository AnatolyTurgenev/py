-- ============================================================
-- HỆ THỐNG QUẢN LÝ PHÒNG KHÁCH SẠN
-- Oracle Database Schema
-- ============================================================

-- Xóa các bảng nếu đã tồn tại (theo thứ tự phụ thuộc)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE HOADON CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE DATPHONG CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE DICHVU CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE PHONG CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE LOAIPHONG CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE KHACHHANG CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE NHANVIEN CASCADE CONSTRAINTS';
    EXECUTE IMMEDIATE 'DROP TABLE TAIKHOAN CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

-- ============================================================
-- BẢNG TÀI KHOẢN (đăng nhập)
-- ============================================================
CREATE TABLE TAIKHOAN (
    MaTK       VARCHAR2(20)  PRIMARY KEY,
    TenDangNhap VARCHAR2(50) NOT NULL UNIQUE,
    MatKhau    VARCHAR2(100) NOT NULL,
    VaiTro     VARCHAR2(20)  DEFAULT 'NhanVien' CHECK (VaiTro IN ('Admin','NhanVien','QuanLy')),
    TrangThai  NUMBER(1)     DEFAULT 1,
    NgayTao    DATE          DEFAULT SYSDATE
);

-- ============================================================
-- BẢNG NHÂN VIÊN
-- ============================================================
CREATE TABLE NHANVIEN (
    MaNV       VARCHAR2(20)  PRIMARY KEY,
    HoTen      VARCHAR2(100) NOT NULL,
    GioiTinh   VARCHAR2(10),
    NgaySinh   DATE,
    CMND       VARCHAR2(20),
    DiaChi     VARCHAR2(200),
    DienThoai  VARCHAR2(15),
    Email      VARCHAR2(100),
    ChucVu     VARCHAR2(50),
    NgayVaoLam DATE          DEFAULT SYSDATE,
    MaTK       VARCHAR2(20)  REFERENCES TAIKHOAN(MaTK)
);

-- ============================================================
-- BẢNG KHÁCH HÀNG
-- ============================================================
CREATE TABLE KHACHHANG (
    MaKH       VARCHAR2(20)  PRIMARY KEY,
    HoTen      VARCHAR2(100) NOT NULL,
    GioiTinh   VARCHAR2(10),
    NgaySinh   DATE,
    CMND       VARCHAR2(20)  UNIQUE,
    QuocTich   VARCHAR2(50)  DEFAULT 'Việt Nam',
    DiaChi     VARCHAR2(200),
    DienThoai  VARCHAR2(15),
    Email      VARCHAR2(100),
    NgayDangKy DATE          DEFAULT SYSDATE,
    GhiChu     VARCHAR2(500)
);

-- ============================================================
-- BẢNG LOẠI PHÒNG
-- ============================================================
CREATE TABLE LOAIPHONG (
    MaLP       VARCHAR2(20)  PRIMARY KEY,
    TenLoai    VARCHAR2(100) NOT NULL,
    MoTa       VARCHAR2(500),
    GiaTheoGio NUMBER(12,2)  DEFAULT 0,
    GiaTheoNgay NUMBER(12,2) NOT NULL,
    SucChua    NUMBER(3)     DEFAULT 2,
    TienNghi   VARCHAR2(500)
);

-- ============================================================
-- BẢNG PHÒNG
-- ============================================================
CREATE TABLE PHONG (
    MaPhong    VARCHAR2(20)  PRIMARY KEY,
    TenPhong   VARCHAR2(50)  NOT NULL,
    Tang       NUMBER(2),
    MaLP       VARCHAR2(20)  NOT NULL REFERENCES LOAIPHONG(MaLP),
    TrangThai  VARCHAR2(20)  DEFAULT 'Trống' CHECK (TrangThai IN ('Trống','Đã Đặt','Đang Dùng','Bảo Trì')),
    MoTa       VARCHAR2(500),
    HinhAnh    VARCHAR2(200)
);

-- ============================================================
-- BẢNG ĐẶT PHÒNG
-- ============================================================
CREATE TABLE DATPHONG (
    MaDP       VARCHAR2(20)  PRIMARY KEY,
    MaKH       VARCHAR2(20)  NOT NULL REFERENCES KHACHHANG(MaKH),
    MaPhong    VARCHAR2(20)  NOT NULL REFERENCES PHONG(MaPhong),
    MaNV       VARCHAR2(20)  REFERENCES NHANVIEN(MaNV),
    NgayDat    DATE          DEFAULT SYSDATE,
    NgayNhanPhong DATE       NOT NULL,
    NgayTraPhong  DATE       NOT NULL,
    SoNguoi    NUMBER(3)     DEFAULT 1,
    TrangThai  VARCHAR2(20)  DEFAULT 'Đã Đặt' CHECK (TrangThai IN ('Đã Đặt','Đang Ở','Đã Trả','Hủy')),
    GhiChu     VARCHAR2(500),
    CONSTRAINT chk_ngay CHECK (NgayTraPhong > NgayNhanPhong)
);

-- ============================================================
-- BẢNG DỊCH VỤ
-- ============================================================
CREATE TABLE DICHVU (
    MaDV       VARCHAR2(20)  PRIMARY KEY,
    TenDV      VARCHAR2(100) NOT NULL,
    LoaiDV     VARCHAR2(50),
    DonGia     NUMBER(12,2)  NOT NULL,
    DonVi      VARCHAR2(30),
    MoTa       VARCHAR2(300),
    TrangThai  NUMBER(1)     DEFAULT 1
);

-- ============================================================
-- BẢNG HÓA ĐƠN
-- ============================================================
CREATE TABLE HOADON (
    MaHD       VARCHAR2(20)  PRIMARY KEY,
    MaDP       VARCHAR2(20)  NOT NULL REFERENCES DATPHONG(MaDP),
    MaNV       VARCHAR2(20)  REFERENCES NHANVIEN(MaNV),
    NgayLap    DATE          DEFAULT SYSDATE,
    TienPhong  NUMBER(15,2)  DEFAULT 0,
    TienDV     NUMBER(15,2)  DEFAULT 0,
    GiamGia    NUMBER(5,2)   DEFAULT 0,
    TongTien   NUMBER(15,2)  DEFAULT 0,
    PhuongThucTT VARCHAR2(30) DEFAULT 'Tiền Mặt',
    TrangThai  VARCHAR2(20)  DEFAULT 'Chưa TT' CHECK (TrangThai IN ('Chưa TT','Đã TT','Hủy')),
    GhiChu     VARCHAR2(500)
);

-- ============================================================
-- SEQUENCES
-- ============================================================
CREATE SEQUENCE SEQ_TAIKHOAN  START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_NHANVIEN  START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_KHACHHANG START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_LOAIPHONG START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_PHONG     START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_DATPHONG  START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_DICHVU    START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE SEQ_HOADON    START WITH 1 INCREMENT BY 1;

-- ============================================================
-- DỮ LIỆU MẪU
-- ============================================================

-- Tài khoản
INSERT INTO TAIKHOAN VALUES ('TK001','admin','admin123','Admin',1,SYSDATE);
INSERT INTO TAIKHOAN VALUES ('TK002','nhanvien1','nv123','NhanVien',1,SYSDATE);
INSERT INTO TAIKHOAN VALUES ('TK003','quanly1','ql123','QuanLy',1,SYSDATE);

-- Nhân viên
INSERT INTO NHANVIEN VALUES ('NV001','Nguyễn Văn An','Nam',DATE '1990-05-15','012345678','Hà Nội','0912345678','an.nv@hotel.com','Quản Lý',SYSDATE,'TK003');
INSERT INTO NHANVIEN VALUES ('NV002','Trần Thị Bình','Nữ',DATE '1995-08-20','098765432','HCM','0987654321','binh.tt@hotel.com','Lễ Tân',SYSDATE,'TK002');
INSERT INTO NHANVIEN VALUES ('NV003','Lê Văn Cường','Nam',DATE '1992-03-10','011223344','Đà Nẵng','0911223344','cuong.lv@hotel.com','Lễ Tân',SYSDATE,NULL);

-- Loại phòng
INSERT INTO LOAIPHONG VALUES ('LP001','Phòng Đơn Standard','Phòng tiêu chuẩn cho 1 người',50000,300000,1,'WiFi, TV, Điều hòa, Tủ lạnh');
INSERT INTO LOAIPHONG VALUES ('LP002','Phòng Đôi Standard','Phòng tiêu chuẩn cho 2 người',80000,500000,2,'WiFi, TV, Điều hòa, Tủ lạnh, Minibar');
INSERT INTO LOAIPHONG VALUES ('LP003','Phòng Deluxe','Phòng cao cấp view đẹp',120000,800000,2,'WiFi, TV 55", Điều hòa, Bồn tắm, Minibar');
INSERT INTO LOAIPHONG VALUES ('LP004','Suite','Phòng Suite sang trọng',200000,1500000,4,'WiFi, TV 65", Điều hòa, Bồn tắm, Phòng khách, Bếp nhỏ');
INSERT INTO LOAIPHONG VALUES ('LP005','Phòng Gia Đình','Phòng rộng cho gia đình',150000,1000000,4,'WiFi, TV, Điều hòa, 2 phòng ngủ');

-- Phòng
INSERT INTO PHONG VALUES ('P101','Phòng 101',1,'LP001','Trống','Phòng đơn tầng 1',NULL);
INSERT INTO PHONG VALUES ('P102','Phòng 102',1,'LP001','Trống','Phòng đơn tầng 1',NULL);
INSERT INTO PHONG VALUES ('P201','Phòng 201',2,'LP002','Trống','Phòng đôi tầng 2',NULL);
INSERT INTO PHONG VALUES ('P202','Phòng 202',2,'LP002','Đang Dùng','Phòng đôi tầng 2',NULL);
INSERT INTO PHONG VALUES ('P301','Phòng 301',3,'LP003','Trống','Phòng Deluxe tầng 3',NULL);
INSERT INTO PHONG VALUES ('P302','Phòng 302',3,'LP003','Đã Đặt','Phòng Deluxe tầng 3',NULL);
INSERT INTO PHONG VALUES ('P401','Phòng 401',4,'LP004','Trống','Suite tầng 4 - View biển',NULL);
INSERT INTO PHONG VALUES ('P501','Phòng 501',5,'LP005','Trống','Phòng gia đình tầng 5',NULL);

-- Khách hàng
INSERT INTO KHACHHANG VALUES ('KH001','Nguyễn Thị Mai','Nữ',DATE '1985-06-15','123456789','Việt Nam','Hà Nội','0901234567','mai.nt@email.com',SYSDATE,NULL);
INSERT INTO KHACHHANG VALUES ('KH002','Trần Văn Hùng','Nam',DATE '1978-11-20','987654321','Việt Nam','HCM','0912345678','hung.tv@email.com',SYSDATE,NULL);
INSERT INTO KHACHHANG VALUES ('KH003','Lê Thị Hoa','Nữ',DATE '1990-03-25','456789123','Việt Nam','Đà Nẵng','0923456789','hoa.lt@email.com',SYSDATE,'Khách VIP');
INSERT INTO KHACHHANG VALUES ('KH004','Phạm Văn Long','Nam',DATE '1982-08-10','789123456','Việt Nam','Hải Phòng','0934567890','long.pv@email.com',SYSDATE,NULL);

-- Dịch vụ
INSERT INTO DICHVU VALUES ('DV001','Bữa Sáng','Ăn Uống',85000,'Người','Buffet sáng tại nhà hàng',1);
INSERT INTO DICHVU VALUES ('DV002','Bữa Trưa','Ăn Uống',150000,'Người','Set menu trưa',1);
INSERT INTO DICHVU VALUES ('DV003','Bữa Tối','Ăn Uống',200000,'Người','Set menu tối cao cấp',1);
INSERT INTO DICHVU VALUES ('DV004','Giặt Ủi','Tiện Ích',50000,'Kg','Dịch vụ giặt ủi',1);
INSERT INTO DICHVU VALUES ('DV005','Spa & Massage','Thư Giãn',350000,'Lần','Massage toàn thân 60 phút',1);
INSERT INTO DICHVU VALUES ('DV006','Đưa Đón Sân Bay','Di Chuyển',200000,'Lượt','Xe đưa đón sân bay',1);
INSERT INTO DICHVU VALUES ('DV007','Minibar','Đồ Uống',100000,'Lần','Minibar trong phòng',1);

-- Đặt phòng mẫu
INSERT INTO DATPHONG VALUES ('DP001','KH002','P202','NV002',SYSDATE,SYSDATE,SYSDATE+3,2,'Đang Ở',NULL);
INSERT INTO DATPHONG VALUES ('DP002','KH003','P302','NV002',SYSDATE,SYSDATE+1,SYSDATE+5,2,'Đã Đặt',NULL);

-- Hóa đơn mẫu
INSERT INTO HOADON VALUES ('HD001','DP001','NV002',SYSDATE,1500000,250000,0,1750000,'Tiền Mặt','Chưa TT',NULL);

COMMIT;

-- ============================================================
-- VIEWS HỮU ÍCH
-- ============================================================

CREATE OR REPLACE VIEW V_THONG_TIN_PHONG AS
SELECT 
    p.MaPhong, p.TenPhong, p.Tang,
    lp.TenLoai, lp.GiaTheoNgay, lp.GiaTheoGio,
    p.TrangThai, lp.SucChua, lp.TienNghi
FROM PHONG p JOIN LOAIPHONG lp ON p.MaLP = lp.MaLP;

CREATE OR REPLACE VIEW V_DATPHONG_CHITIET AS
SELECT 
    dp.MaDP, kh.HoTen AS TenKhach, kh.DienThoai,
    p.TenPhong, lp.TenLoai,
    dp.NgayNhanPhong, dp.NgayTraPhong,
    (dp.NgayTraPhong - dp.NgayNhanPhong) AS SoNgay,
    dp.SoNguoi, dp.TrangThai AS TrangThaiDP,
    nv.HoTen AS TenNhanVien
FROM DATPHONG dp
JOIN KHACHHANG kh ON dp.MaKH = kh.MaKH
JOIN PHONG p ON dp.MaPhong = p.MaPhong
JOIN LOAIPHONG lp ON p.MaLP = lp.MaLP
LEFT JOIN NHANVIEN nv ON dp.MaNV = nv.MaNV;

CREATE OR REPLACE VIEW V_DOANHTHU_THANG AS
SELECT 
    TO_CHAR(NgayLap,'MM/YYYY') AS Thang,
    COUNT(*) AS SoHoaDon,
    SUM(TienPhong) AS DoanhThuPhong,
    SUM(TienDV) AS DoanhThuDV,
    SUM(TongTien) AS TongDoanhThu
FROM HOADON
WHERE TrangThai = 'Đã TT'
GROUP BY TO_CHAR(NgayLap,'MM/YYYY')
ORDER BY Thang;

PRINT 'Database đã được tạo thành công!';
