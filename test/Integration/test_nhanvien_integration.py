# test/Integration/test_nhanvien_integration.py
import sqlite3
import pytest
from controllers.NhanVienController import NhanVienController
import database.db_connect as dbh


def _has_column(conn, table, col):
    """Trả về True nếu bảng có cột col."""
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == col for r in info)


def _ensure_table_and_columns():
    """
    Vá schema chỉ trong TEST:
      - Tạo bảng NhanVien nếu chưa có.
      - Bổ sung các cột cần dùng nếu thiếu: MaNV, Ten, Email, ChucVu, NgaySinh.
    Mục tiêu: test chạy được trên DB cũ mà không sửa code hệ thống.
    """
    with sqlite3.connect(dbh.DB_PATH) as conn:
        # Tạo bảng tối thiểu
        conn.execute("""
            CREATE TABLE IF NOT EXISTS NhanVien (
                MaNV   TEXT PRIMARY KEY,
                Ten    TEXT
            )
        """)
        # Bổ sung các cột thiếu
        if not _has_column(conn, "NhanVien", "Email"):
            conn.execute("ALTER TABLE NhanVien ADD COLUMN Email TEXT")
        if not _has_column(conn, "NhanVien", "ChucVu"):
            conn.execute("ALTER TABLE NhanVien ADD COLUMN ChucVu TEXT")
        if not _has_column(conn, "NhanVien", "NgaySinh"):
            conn.execute("ALTER TABLE NhanVien ADD COLUMN NgaySinh TEXT")
        conn.commit()


@pytest.mark.describe("Kiểm thử tích hợp module Nhân Viên")
class TestNhanVienIntegration:
    """
    Chỉ chỉnh test để chủ động tạo/ vá bảng NhanVien khi thiếu cột,
    tránh phụ thuộc vào schema ngoài hệ thống.
    """

    @classmethod
    def setup_class(cls):
        _ensure_table_and_columns()

    def setup_method(self):
        # Dọn dữ liệu test để tránh trùng khóa
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("DELETE FROM NhanVien WHERE MaNV IN ('NV01')")
            conn.commit()

    def test_add_edit_delete(self):
        ctl = NhanVienController()

        # Thêm nhân viên mới (sử dụng mã NV01 để kiểm tra tồn tại)
        ctl.add("NV01", "Hùng", "hung@gmail.com", "Phục vụ", "1999-05-01")
        assert ctl.exist("NV01"), "Nhân viên NV01 chưa được thêm vào CSDL"

        # Sửa thông tin nhân viên
        ctl.edit("NV01", "Hùng Nguyễn", "hung@gmail.com", "Phục vụ", "1999-05-01")

        # Tìm kiếm lại
        ketqua_search = ctl.search("Hùng Nguyễn")
        assert ketqua_search is not None and len(ketqua_search) > 0, "Không tìm thấy nhân viên sau khi sửa"

        # Xóa nhân viên
        ctl.delete("NV01")
        assert not ctl.exist("NV01"), "Nhân viên NV01 chưa được xóa khỏi CSDL"

    def test_search_not_found(self):
        ctl = NhanVienController()
        ketqua = ctl.search("Không tồn tại")
        assert ketqua == [] or ketqua is None, "Kết quả tìm kiếm sai: phải rỗng khi không có nhân viên"
