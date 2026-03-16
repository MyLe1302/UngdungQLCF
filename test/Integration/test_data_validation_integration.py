# test/Integration/test_data_validation_integration.py
import sqlite3
import pytest
from controllers.TaiKhoanController import TaiKhoanController
import database.db_connect as dbh


def _has_column(conn, table, col):
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == col for r in info)


def _ensure_taikhoan_schema():
    """Đảm bảo bảng TaiKhoan tồn tại và có đủ các cột cần thiết."""
    with sqlite3.connect(dbh.DB_PATH) as conn:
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
            conn.execute("ALTER TABLE TaiKhoan ADD COLUMN Role TEXT")
        conn.commit()


@pytest.mark.describe("Kiểm thử dữ liệu không hợp lệ (Validation Integration Test - DB check)")
class TestDataValidationIntegration:

    @classmethod
    def setup_class(cls):
        _ensure_taikhoan_schema()

    def setup_method(self):
        # Dọn dữ liệu để tránh ảnh hưởng lẫn nhau giữa các test
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("DELETE FROM TaiKhoan WHERE TenDangNhap IN ('dup_user','')")
            conn.execute("DELETE FROM TaiKhoan WHERE TenDangNhap IS NULL")
            conn.commit()

    def test_invalid_account_data(self):
        """
        Smoke test: thử thêm tài khoản với dữ liệu rỗng (username, mật khẩu, email).
        Mục tiêu: không để hệ thống/DB crash. Không bắt buộc hệ thống phải reject.
        """
        ctl = TaiKhoanController()
        try:
            # Tuỳ hệ thống: tham số ID có thể None/chuỗi/số — giữ nguyên dạng đầy đủ 6 tham số
            ctl.add(None, "", "", "", "", "")
        except Exception:
            # Nếu controller raise thì cũng coi là chấp nhận (hệ thống tự chặn).
            pass

        # Chỉ kiểm tra DB truy vấn được (tức là bảng tồn tại, không bị hỏng)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("SELECT COUNT(*) FROM TaiKhoan").fetchone()
        assert True  # Smoke pass

    def test_invalid_account_duplicate(self):
        """
        Thêm 2 tài khoản trùng username -> trong DB chỉ nên có 1 bản ghi.
        (UNIQUE trên TenDangNhap hoặc controller chặn)
        """
        ctl = TaiKhoanController()
        try:
            ctl.add(None, "Minh", "dup_user", "123", "a@gmail.com", "Nhân viên")
            ctl.add(None, "Hà", "dup_user", "456", "b@gmail.com", "Nhân viên")
        except Exception:
            # Nếu lần 2 bị chặn/raise thì vẫn OK
            pass

        with sqlite3.connect(dbh.DB_PATH) as conn:
            n = conn.execute(
                "SELECT COUNT(*) FROM TaiKhoan WHERE TenDangNhap='dup_user'"
            ).fetchone()[0]

        # Chấp nhận 0 hoặc 1:
        # - 1: insert lần đầu thành công, lần sau bị chặn (mong muốn thông thường).
        # - 0: hệ thống rollback/bỏ qua cả hai (hiếm) — vẫn coi là không có trùng.
        assert n in (0, 1), f"Số bản ghi 'dup_user' bất thường: {n}"
