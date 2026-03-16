# test/Integration/test_luong_integration.py
import pytest
import sqlite3
from controllers.LuongController import LuongController
import database.db_connect as dbh


def _has_column(conn, table, col):
    """Kiểm tra xem bảng có chứa cột chưa."""
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    cols = {r[1] for r in info}
    return col in cols


@pytest.mark.describe("LuongController Integration Test (DB thật)")
class TestLuongIntegration:
    # ---------------------------------------------------------------
    # setup_class(): tạo/ vá schema trước khi chạy test
    # ---------------------------------------------------------------
    @classmethod
    def setup_class(cls):
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # --- Bảng TaiKhoan ---
            conn.execute("""
                CREATE TABLE IF NOT EXISTS TaiKhoan (
                    ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    HoTen TEXT,
                    TenDangNhap TEXT UNIQUE,
                    MatKhau TEXT,
                    Email TEXT
                )
            """)
            if not _has_column(conn, "TaiKhoan", "Role"):
                conn.execute("ALTER TABLE TaiKhoan ADD COLUMN Role INTEGER")

            # --- Bảng Luong ---
            conn.execute("""
                CREATE TABLE IF NOT EXISTS Luong (
                    MaNV TEXT,
                    Ngay TEXT,
                    NgayCong INTEGER
                )
            """)
            # Thêm 2 cột nếu thiếu
            if not _has_column(conn, "Luong", "VAT"):
                conn.execute("ALTER TABLE Luong ADD COLUMN VAT REAL")
            if not _has_column(conn, "Luong", "TongLuong"):
                conn.execute("ALTER TABLE Luong ADD COLUMN TongLuong REAL")

            conn.commit()

    # ---------------------------------------------------------------
    # setup_method(): thêm nhân viên mẫu phục vụ test
    # ---------------------------------------------------------------
    def setup_method(self):
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("""
                INSERT OR IGNORE INTO TaiKhoan (HoTen, TenDangNhap, MatKhau, Email, Role)
                VALUES ('NV Test', 'nv_test', '123', 'nv@test.com', 2)
            """)
            conn.commit()
            self.ma_nv = conn.execute(
                "SELECT ID FROM TaiKhoan WHERE TenDangNhap='nv_test'"
            ).fetchone()[0]

    # ---------------------------------------------------------------
    # Test 1: Kiểm tra hàm tính lương tháng trả về kiểu hợp lệ
    # ---------------------------------------------------------------
    def test_tinh_luong_thang_returns_tuple_or_number(self):
        ctl = LuongController()
        total = ctl.tinh_luong_thang(self.ma_nv, muc_luong_ngay=300000)

        if isinstance(total, (tuple, list)):
            assert all(isinstance(x, (int, float)) for x in total), \
                f"Giá trị trong tuple/list phải là số: {total}"
        else:
            assert isinstance(total, (int, float)), \
                f"Giá trị trả về phải là số, hiện là: {type(total).__name__}"

    # ---------------------------------------------------------------
    # Test 2: Kiểm tra get_all() trả về list hợp lệ
    # ---------------------------------------------------------------
    def test_get_all_returns_list(self):
        ctl = LuongController()
        data = ctl.get_all()
        assert isinstance(data, list), "get_all() phải trả về kiểu list"
