# test/Integration/test_sanpham_integration.py
import sqlite3
import uuid
import pytest
from controllers.SanPhamController import SanPhamController
import database.db_connect as dbh


def _has_column(conn, table, col):
    """Trả về True nếu bảng `table` có cột `col`."""
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == col for r in info)


def _ensure_sanpham_table():
    """
    Vá schema TẠI FILE TEST:
    - Tạo bảng SanPham nếu chưa có
    - Bổ sung các cột còn thiếu để khớp với controller/model:
      MaSP, TenSP, LoaiSP, Gia, SoLuong, Anh
    """
    with sqlite3.connect(dbh.DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS SanPham (
                MaSP   TEXT PRIMARY KEY,
                TenSP  TEXT
            )
        """)
        if not _has_column(conn, "SanPham", "LoaiSP"):
            conn.execute("ALTER TABLE SanPham ADD COLUMN LoaiSP TEXT")
        if not _has_column(conn, "SanPham", "Gia"):
            conn.execute("ALTER TABLE SanPham ADD COLUMN Gia REAL")
        if not _has_column(conn, "SanPham", "SoLuong"):
            conn.execute("ALTER TABLE SanPham ADD COLUMN SoLuong INTEGER")
        if not _has_column(conn, "SanPham", "Anh"):
            conn.execute("ALTER TABLE SanPham ADD COLUMN Anh TEXT")
        conn.commit()


def _ensure_congthuc_table():
    """
    Vá thêm bảng CongThuc (vì SanPhamModel._chinh_kho_theo_cong_thuc() sẽ SELECT bảng này):
      - Cột được model query: MaNL, TenNL, SoLuongCan
      - Khóa liên kết theo MaSP
    Bảng có thể rỗng (không cần dữ liệu) để tránh lỗi khi INSERT sản phẩm.
    """
    with sqlite3.connect(dbh.DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS CongThuc (
                MaSP       TEXT,
                MaNL       TEXT,
                TenNL      TEXT,
                SoLuongCan REAL
            )
        """)
        conn.commit()


@pytest.mark.describe("Kiểm thử tích hợp module Sản Phẩm (vá schema ở TEST, không sửa hệ thống)")
class TestSanPhamIntegration:
    @classmethod
    def setup_class(cls):
        # Đảm bảo bảng/ cột tồn tại trước khi chạy mọi test
        _ensure_sanpham_table()
        _ensure_congthuc_table()

    def setup_method(self):
        # Dọn các bản ghi test cũ để không đụng key (SP_* là do test sinh ra)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("DELETE FROM SanPham WHERE MaSP LIKE 'SP_%'")
            conn.commit()

    def test_add_edit_delete(self):
        """
        Quy trình: thêm -> kiểm tra -> sửa -> kiểm tra -> xóa -> kiểm tra.
        """
        def random_masp():
            return "SP_" + uuid.uuid4().hex[:6]

        ctl = SanPhamController()
        ma_sp = random_masp()

        # Thêm sản phẩm mới
        ctl.add(ma_sp, "Cà phê Americano", "Cafe", 20000, 5)

        # Tìm theo tên để xác nhận đã thêm
        sp = ctl.find_by_name("Cà phê Americano")
        assert sp is not None, "Không tìm thấy sản phẩm sau khi thêm"

        # Sửa thông tin
        ctl.edit(ma_sp, "Cà phê dừa", "Cafe", 25000, 10)

        # Kiểm tra lại tên/giá sau khi sửa
        sp2 = ctl.find_by_name("Cà phê dừa")
        assert sp2 is not None, "Không tìm thấy sản phẩm sau khi sửa"
        assert getattr(sp2, "Gia", 0) == 25000, f"Giá chưa cập nhật, hiện tại là {getattr(sp2, 'Gia', 0)}"

        # Xóa và xác nhận đã xóa
        ctl.delete(ma_sp)
        assert not ctl.exist(ma_sp), "Sản phẩm chưa được xóa"

    def test_search_and_category(self):
        """
        Kiểm tra tìm kiếm theo từ khóa và đọc danh mục sản phẩm.
        """
        def random_masp():
            return "SP_" + uuid.uuid4().hex[:6]

        ctl = SanPhamController()
        ma_sp = random_masp()

        # Thêm dữ liệu để test search
        ctl.add(ma_sp, "Trà sữa", "Trà", 30000, 20)

        # Tìm kiếm phải có kết quả
        results = ctl.search("Trà")
        assert results is not None and len(results) > 0, "Tìm kiếm không trả về kết quả như mong đợi"

        # get_categories phải trả về list/tuple
        cats = ctl.get_categories()
        assert isinstance(cats, (list, tuple)), "Hàm get_categories() phải trả về list hoặc tuple"

        # Dọn dữ liệu test
        ctl.delete(ma_sp)
