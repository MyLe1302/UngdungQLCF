# test/Integration/test_hoadon_integration.py
import sqlite3
import pytest
from controllers.HoaDonController import HoaDonController
import database.db_connect as dbh


def _has_column(conn, table, col):
    """
    Trả về True nếu bảng `table` hiện có cột `col` trong schema SQLite.
    Dùng PRAGMA table_info để đọc danh sách cột hiện có.
    """
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    cols = {r[1] for r in info}  # r[1] = column name
    return col in cols


def _ensure_table_and_columns():
    """
    Chuẩn bị schema TEST cho 2 bảng HoaDon / ChiTietHoaDon để phù hợp API hiện tại.
    Lưu ý: chỉ tác động ở LỚP TEST — không chỉnh code hệ thống.

    Mục tiêu đồng bộ schema với cách HoaDonModel/HoaDonController đang sử dụng:
      - Bảng HoaDon:   cột MaHD (PRIMARY KEY), TenKH, VAT, Ngay, Tong
      - Bảng ChiTietHoaDon: cột MaHD, MaSP, TenSP, SoLuong, Gia, Ngay, Tong, VAT

    Nếu một bảng đã tồn tại nhưng thiếu cột nào đó, test sẽ tự động ADD COLUMN
    để tránh lỗi "no such column" khi gọi các phương thức controller/model hiện hữu.
    """
    with sqlite3.connect(dbh.DB_PATH) as conn:
        # 1) Tạo bảng HoaDon nếu chưa có (chỉ với các cột tối thiểu),
        #    sau đó vá dần các cột còn thiếu theo API.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS HoaDon (
                MaHD TEXT PRIMARY KEY,
                TenKH TEXT
            )
        """)
        # Vá cột thiếu
        if not _has_column(conn, "HoaDon", "VAT"):
            conn.execute("ALTER TABLE HoaDon ADD COLUMN VAT REAL")
        if not _has_column(conn, "HoaDon", "Ngay"):
            conn.execute("ALTER TABLE HoaDon ADD COLUMN Ngay TEXT")
        if not _has_column(conn, "HoaDon", "Tong"):
            conn.execute("ALTER TABLE HoaDon ADD COLUMN Tong REAL")

        # 2) Tạo bảng ChiTietHoaDon nếu chưa có (tối thiểu),
        #    rồi vá các cột còn thiếu cho đúng chữ ký controller/model.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ChiTietHoaDon (
                MaHD TEXT,
                MaSP TEXT
            )
        """)
        # Bổ sung các cột được model/controller sử dụng
        if not _has_column(conn, "ChiTietHoaDon", "TenSP"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN TenSP TEXT")
        if not _has_column(conn, "ChiTietHoaDon", "SoLuong"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN SoLuong INTEGER")
        if not _has_column(conn, "ChiTietHoaDon", "Gia"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN Gia REAL")
        if not _has_column(conn, "ChiTietHoaDon", "Ngay"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN Ngay TEXT")
        if not _has_column(conn, "ChiTietHoaDon", "Tong"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN Tong REAL")
        # Cột VAT là tuỳ chọn: nếu model có dùng thì cũng đã sẵn sàng
        if not _has_column(conn, "ChiTietHoaDon", "VAT"):
            conn.execute("ALTER TABLE ChiTietHoaDon ADD COLUMN VAT REAL")

        conn.commit()


@pytest.mark.describe("HoaDonController Integration Test")
class TestHoaDonIntegration:
    """
    Bộ kiểm thử tích hợp cho quản lý hóa đơn.
    Ý tưởng chính:
      - Test sẽ tự "vá" schema nếu DB hiện tại đang thiếu cột so với API đang dùng.
      - Tránh sửa code hệ thống, chỉ điều chỉnh dữ liệu/ schema ở lớp test.
    """

    @classmethod
    def setup_class(cls):
        """
        Chạy một lần trước toàn bộ class:
        Đảm bảo schema có đủ cột để các lệnh INSERT/SELECT trong controller/model không lỗi.
        """
        _ensure_table_and_columns()

    def setup_method(self):
        """
        Chạy trước mỗi test case:
        Xoá dữ liệu có thể trùng khoá chính từ lần chạy trước để testcase độc lập, lặp lại được.
        """
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("DELETE FROM ChiTietHoaDon WHERE MaHD IN ('HD01','HD02')")
            conn.execute("DELETE FROM HoaDon WHERE MaHD IN ('HD01','HD02')")
            conn.commit()

    def test_add_find_delete_bill(self):
        """
        Kịch bản: thêm -> tìm -> xóa một hoá đơn.
        Kỳ vọng:
          - Sau khi thêm: find_by_id trả về object khác None.
          - Sau khi xóa: find_by_id trả về None.
        """
        ctl = HoaDonController()

        ctl.add_bill("HD01", "Nam", 0.1, "2025-09-30", 50000)
        assert ctl.find_by_id("HD01") is not None, "Không tìm thấy hóa đơn vừa thêm"

        ctl.delete("HD01")
        assert ctl.find_by_id("HD01") is None, "Hóa đơn chưa được xóa khỏi DB"

    def test_add_bill_with_detail(self):
        """
        Kịch bản: thêm hoá đơn kèm chi tiết.
        Lưu ý:
          - Tên cột chi tiết khớp với phần vá schema ở _ensure_table_and_columns().
          - Sau khi thêm chi tiết, get_bill_details phải có dữ liệu.
        """
        ctl = HoaDonController()

        # Thêm hoá đơn chính
        ctl.add_bill("HD02", "An", 0.05, "2025-09-30", 70000)

        # Thêm chi tiết hoá đơn
        ctl.add_bill_detail(
            "HD02",        # MaHD
            "SP01",        # MaSP
            "Cà phê",      # TenSP
            2,             # SoLuong
            20000,         # Gia
            "2025-09-30",  # Ngay
            40000          # Tong
        )

        details = ctl.get_bill_details("HD02")
        assert details is not None and len(details) > 0, "Không có chi tiết hóa đơn được thêm"

        # Dọn dữ liệu
        ctl.delete("HD02")
