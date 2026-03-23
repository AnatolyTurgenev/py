# db/database.py
import oracledb
from config import DB_CONFIG

# Thick mode cho Oracle 11g - sửa đường dẫn nếu khác
try:
    oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_19")
except Exception as e:
    print(f"[init_oracle_client] {e}")

class Database:
    _instance = None

    def __init__(self):
        self.connection = None
        self.connect()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = Database()
        return cls._instance

    def connect(self):
        self.connection = oracledb.connect(
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            dsn=DB_CONFIG['dsn']
        )
        print("✅ Kết nối Oracle thành công!")

    def get_connection(self):
        try:
            self.connection.ping()
        except:
            self.connect()
        return self.connection

    def execute_query(self, sql, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params or [])
            rows = cursor.fetchall()
            cols = [d[0] for d in cursor.description] if cursor.description else []
            return rows, cols
        finally:
            cursor.close()

    def execute_dml(self, sql, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params or [])
            conn.commit()
            return cursor.rowcount
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

    # ══════════════════════════════════════════════════════════
    # ĐĂNG NHẬP
    # ══════════════════════════════════════════════════════════
    def check_login(self, username, password):
        try:
            rows, _ = self.execute_query(
                "SELECT MaTK, TenDangNhap, VaiTro FROM TAIKHOAN "
                "WHERE TenDangNhap=:1 AND MatKhau=:2 AND TrangThai=1",
                [username, password]
            )
            print(f"Login query result: {rows}")
            if rows:
                return {
                    'MaTK': rows[0][0],
                    'TenDangNhap': rows[0][1],
                    'VaiTro': rows[0][2]
                }
            return None
        except Exception as e:
            print(f"Login error: {e}")
            return None

    # ══════════════════════════════════════════════════════════
    # GET DATA
    # ══════════════════════════════════════════════════════════
    def get_data(self, table):
        queries = {
            'khachhang': """
                SELECT MaKH, HoTen, GioiTinh,
                       TO_CHAR(NgaySinh,'DD/MM/YYYY'),
                       CMND, QuocTich, DiaChi, DienThoai, Email,
                       NVL(GhiChu,'')
                FROM KHACHHANG ORDER BY MaKH""",

            'loaiphong': """
                SELECT MaLP, TenLoai,
                       TO_CHAR(NVL(GiaTheoGio,0),'FM999999999'),
                       TO_CHAR(GiaTheoNgay,'FM999999999'),
                       SucChua, NVL(TienNghi,'')
                FROM LOAIPHONG ORDER BY MaLP""",

            'phong': """
                SELECT p.MaPhong, p.TenPhong, TO_CHAR(p.Tang),
                       p.MaLP, lp.TenLoai, p.TrangThai
                FROM PHONG p
                JOIN LOAIPHONG lp ON p.MaLP = lp.MaLP
                ORDER BY p.MaPhong""",

            'nhanvien': """
                SELECT MaNV, HoTen, NVL(GioiTinh,''),
                       TO_CHAR(NgaySinh,'DD/MM/YYYY'),
                       NVL(CMND,''), NVL(DiaChi,''),
                       NVL(DienThoai,''), NVL(Email,''), NVL(ChucVu,'')
                FROM NHANVIEN ORDER BY MaNV""",

            'dichvu': """
                SELECT MaDV, TenDV, NVL(LoaiDV,''),
                       TO_CHAR(DonGia,'FM999999999'),
                       NVL(DonVi,''), NVL(MoTa,''),
                       CASE TrangThai WHEN 1 THEN 'Hoat dong' ELSE 'Ngung' END
                FROM DICHVU ORDER BY MaDV""",

            'datphong': """
                SELECT dp.MaDP, dp.MaKH, kh.HoTen,
                       dp.MaPhong, p.TenPhong,
                       NVL(nv.HoTen,''),
                       TO_CHAR(dp.NgayDat,'DD/MM/YYYY'),
                       TO_CHAR(dp.NgayNhanPhong,'DD/MM/YYYY'),
                       TO_CHAR(dp.NgayTraPhong,'DD/MM/YYYY'),
                       TO_CHAR(dp.SoNguoi), dp.TrangThai
                FROM DATPHONG dp
                JOIN KHACHHANG kh ON dp.MaKH = kh.MaKH
                JOIN PHONG p ON dp.MaPhong = p.MaPhong
                LEFT JOIN NHANVIEN nv ON dp.MaNV = nv.MaNV
                ORDER BY dp.MaDP""",

            'hoadon': """
                SELECT hd.MaHD, hd.MaDP, kh.HoTen, p.TenPhong,
                       TO_CHAR(hd.NgayLap,'DD/MM/YYYY'),
                       TO_CHAR(hd.TienPhong,'FM999999999'),
                       TO_CHAR(hd.TienDV,'FM999999999'),
                       TO_CHAR(hd.GiamGia),
                       TO_CHAR(hd.TongTien,'FM999999999'),
                       hd.PhuongThucTT, hd.TrangThai
                FROM HOADON hd
                JOIN DATPHONG dp ON hd.MaDP = dp.MaDP
                JOIN KHACHHANG kh ON dp.MaKH = kh.MaKH
                JOIN PHONG p ON dp.MaPhong = p.MaPhong
                ORDER BY hd.MaHD""",
        }
        if table not in queries:
            return []
        rows, _ = self.execute_query(queries[table])
        return [tuple(str(v) if v is not None else '' for v in r) for r in rows]

    # ══════════════════════════════════════════════════════════
    # ADD
    # ══════════════════════════════════════════════════════════
    def add_record(self, table, record):
        try:
            if table == 'khachhang':
                ngay = record[3] if record[3] and record[3].strip() else None
                self.execute_dml("""
                    INSERT INTO KHACHHANG
                    (MaKH,HoTen,GioiTinh,NgaySinh,CMND,QuocTich,DiaChi,DienThoai,Email,GhiChu)
                    VALUES(:1,:2,:3,TO_DATE(:4,'DD/MM/YYYY'),:5,:6,:7,:8,:9,:10)""",
                    [record[0],record[1],record[2],ngay,
                     record[4],record[5],record[6],record[7],record[8],record[9]])

            elif table == 'loaiphong':
                self.execute_dml("""
                    INSERT INTO LOAIPHONG
                    (MaLP,TenLoai,MoTa,GiaTheoGio,GiaTheoNgay,SucChua,TienNghi)
                    VALUES(:1,:2,:3,:4,:5,:6,:7)""",
                    [record[0], record[1], '',
                     float(str(record[2]).replace(',','') or 0),
                     float(str(record[3]).replace(',','') or 0),
                     int(record[4] or 2), record[5]])

            elif table == 'phong':
                self.execute_dml("""
                    INSERT INTO PHONG (MaPhong,TenPhong,Tang,MaLP,TrangThai,MoTa)
                    VALUES(:1,:2,:3,:4,:5,:6)""",
                    [record[0], record[1],
                     int(record[2] or 1), record[3],
                     record[5] if len(record) > 5 else 'Trong', ''])

            elif table == 'nhanvien':
                ngay = record[3] if record[3] and record[3].strip() else None
                self.execute_dml("""
                    INSERT INTO NHANVIEN
                    (MaNV,HoTen,GioiTinh,NgaySinh,CMND,DiaChi,DienThoai,Email,ChucVu)
                    VALUES(:1,:2,:3,TO_DATE(:4,'DD/MM/YYYY'),:5,:6,:7,:8,:9)""",
                    [record[0],record[1],record[2],ngay,
                     record[4],record[5],record[6],record[7],record[8]])

            elif table == 'dichvu':
                self.execute_dml("""
                    INSERT INTO DICHVU (MaDV,TenDV,LoaiDV,DonGia,DonVi,MoTa,TrangThai)
                    VALUES(:1,:2,:3,:4,:5,:6,1)""",
                    [record[0], record[1], record[2],
                     float(str(record[3]).replace(',','') or 0),
                     record[4], record[5]])

            elif table == 'datphong':
                ma_nv = self._get_ma_nv(record[5]) if record[5] else None
                self.execute_dml("""
                    INSERT INTO DATPHONG
                    (MaDP,MaKH,MaPhong,MaNV,NgayDat,NgayNhanPhong,NgayTraPhong,SoNguoi,TrangThai)
                    VALUES(:1,:2,:3,:4,SYSDATE,
                           TO_DATE(:5,'DD/MM/YYYY'),
                           TO_DATE(:6,'DD/MM/YYYY'),:7,:8)""",
                    [record[0], record[1], record[3], ma_nv,
                     record[7], record[8],
                     int(record[9] or 1),
                     record[10] or 'Da Dat'])

            elif table == 'hoadon':
                self.execute_dml("""
                    INSERT INTO HOADON
                    (MaHD,MaDP,MaNV,NgayLap,TienPhong,TienDV,GiamGia,TongTien,PhuongThucTT,TrangThai)
                    VALUES(:1,:2,:3,SYSDATE,:4,:5,:6,:7,:8,:9)""",
                    [record[0], record[1], None,
                     float(str(record[5]).replace(',','') or 0),
                     float(str(record[6]).replace(',','') or 0),
                     float(str(record[7]).replace(',','') or 0),
                     float(str(record[8]).replace(',','') or 0),
                     record[9] or 'Tien Mat',
                     record[10] or 'Chua TT'])
            return True
        except Exception as e:
            raise Exception(f"Lỗi thêm dữ liệu: {e}")

    # ══════════════════════════════════════════════════════════
    # UPDATE
    # ══════════════════════════════════════════════════════════
    def update_record(self, table, index, record):
        try:
            if table == 'khachhang':
                ngay = record[3] if record[3] and str(record[3]).strip() else None
                self.execute_dml("""
                    UPDATE KHACHHANG SET
                    HoTen=:1,GioiTinh=:2,NgaySinh=TO_DATE(:3,'DD/MM/YYYY'),
                    CMND=:4,QuocTich=:5,DiaChi=:6,DienThoai=:7,Email=:8,GhiChu=:9
                    WHERE MaKH=:10""",
                    [record[1],record[2],ngay,record[4],
                     record[5],record[6],record[7],record[8],record[9],record[0]])

            elif table == 'loaiphong':
                self.execute_dml("""
                    UPDATE LOAIPHONG SET
                    TenLoai=:1,GiaTheoGio=:2,GiaTheoNgay=:3,SucChua=:4,TienNghi=:5
                    WHERE MaLP=:6""",
                    [record[1],
                     float(str(record[2]).replace(',','') or 0),
                     float(str(record[3]).replace(',','') or 0),
                     int(record[4] or 2), record[5], record[0]])

            elif table == 'phong':
                self.execute_dml("""
                    UPDATE PHONG SET TenPhong=:1,Tang=:2,MaLP=:3,TrangThai=:4
                    WHERE MaPhong=:5""",
                    [record[1], int(record[2] or 1),
                     record[3],
                     record[5] if len(record) > 5 else 'Trong',
                     record[0]])

            elif table == 'nhanvien':
                ngay = record[3] if record[3] and str(record[3]).strip() else None
                self.execute_dml("""
                    UPDATE NHANVIEN SET
                    HoTen=:1,GioiTinh=:2,NgaySinh=TO_DATE(:3,'DD/MM/YYYY'),
                    CMND=:4,DiaChi=:5,DienThoai=:6,Email=:7,ChucVu=:8
                    WHERE MaNV=:9""",
                    [record[1],record[2],ngay,
                     record[4],record[5],record[6],record[7],record[8],record[0]])

            elif table == 'dichvu':
                self.execute_dml("""
                    UPDATE DICHVU SET
                    TenDV=:1,LoaiDV=:2,DonGia=:3,DonVi=:4,MoTa=:5
                    WHERE MaDV=:6""",
                    [record[1], record[2],
                     float(str(record[3]).replace(',','') or 0),
                     record[4], record[5], record[0]])

            elif table == 'datphong':
                self.execute_dml("""
                    UPDATE DATPHONG SET
                    NgayNhanPhong=TO_DATE(:1,'DD/MM/YYYY'),
                    NgayTraPhong=TO_DATE(:2,'DD/MM/YYYY'),
                    SoNguoi=:3, TrangThai=:4
                    WHERE MaDP=:5""",
                    [record[7], record[8],
                     int(record[9] or 1),
                     record[10] or 'Da Dat', record[0]])

            elif table == 'hoadon':
                self.execute_dml("""
                    UPDATE HOADON SET
                    TienPhong=:1,TienDV=:2,GiamGia=:3,TongTien=:4,
                    PhuongThucTT=:5,TrangThai=:6
                    WHERE MaHD=:7""",
                    [float(str(record[5]).replace(',','') or 0),
                     float(str(record[6]).replace(',','') or 0),
                     float(str(record[7]).replace(',','') or 0),
                     float(str(record[8]).replace(',','') or 0),
                     record[9], record[10], record[0]])
            return True
        except Exception as e:
            raise Exception(f"Lỗi cập nhật: {e}")

    # ══════════════════════════════════════════════════════════
    # DELETE
    # ══════════════════════════════════════════════════════════
    def delete_record(self, table, ma_record):
        pk_map = {
            'khachhang': ('KHACHHANG', 'MaKH'),
            'loaiphong':  ('LOAIPHONG', 'MaLP'),
            'phong':      ('PHONG',     'MaPhong'),
            'nhanvien':   ('NHANVIEN',  'MaNV'),
            'dichvu':     ('DICHVU',    'MaDV'),
            'datphong':   ('DATPHONG',  'MaDP'),
            'hoadon':     ('HOADON',    'MaHD'),
        }
        if table in pk_map:
            tbl, pk = pk_map[table]
            self.execute_dml(
                f"DELETE FROM {tbl} WHERE {pk}=:1", [ma_record])
        return True

    def _get_ma_nv(self, ten_nv):
        if not ten_nv or not str(ten_nv).strip():
            return None
        rows, _ = self.execute_query(
            "SELECT MaNV FROM NHANVIEN WHERE HoTen=:1", [ten_nv])
        return rows[0][0] if rows else None

    def close(self):
        if self.connection:
            self.connection.close()
            print("🔌 Đã đóng kết nối Oracle")
