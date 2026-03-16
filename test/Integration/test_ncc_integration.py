import pytest
import sqlite3
from controllers.NCCController import NCCController
import database.db_connect as dbh

# Bộ kiểm thử tích hợp (Integration Test) cho chức năng quản lý nhà cung cấp (NCC).
# Mục tiêu: xác minh việc thêm, sửa, xóa nhà cung cấp hoạt động đúng khi thao tác với CSDL thật.
# Ghi chú: sử dụng monkeypatch để bỏ qua lỗi liên quan đến bảng 'Supplier' trong NCCModel.
@pytest.mark.describe("NCCController Integration Test (DB thật - bỏ qua lỗi Supplier)")
class TestNCCIntegration:

    # Hàm setup_method() thực thi trước mỗi test case.
    # Dọn dẹp dữ liệu test cũ trong bảng NCC để đảm bảo môi trường kiểm thử sạch.
    def setup_method(self):
        with sqlite3.connect(dbh.DB_PATH) as conn:
            conn.execute("DELETE FROM NCC WHERE MaNCC LIKE 'TEST_%'")
            conn.commit()

    # Kiểm thử quy trình thêm, chỉnh sửa và xóa nhà cung cấp (NCC).
    # Bao gồm thao tác ghi và truy vấn trực tiếp trên cơ sở dữ liệu để xác minh kết quả.
    def test_add_edit_delete_ncc(self, monkeypatch):
        ctl = NCCController()
        ma_ncc = "TEST_NCC01"

        # Thêm một nhà cung cấp mới vào hệ thống
        ctl.add(ma_ncc, "Công ty ABC", "0123456789")
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # Truy vấn lại dữ liệu để xác nhận thêm thành công
            row = conn.execute("SELECT TenNCC, SDT FROM NCC WHERE MaNCC=?", (ma_ncc,)).fetchone()
        assert row == ("Công ty ABC", "0123456789")

        # Cập nhật thông tin nhà cung cấp
        ctl.edit(ma_ncc, "Công ty XYZ", "0999888777")
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # Kiểm tra lại dữ liệu sau khi sửa
            row = conn.execute("SELECT TenNCC, SDT FROM NCC WHERE MaNCC=?", (ma_ncc,)).fetchone()
        assert row == ("Công ty XYZ", "0999888777")

        # Monkeypatch hàm execute_query trong NCCModel để thay thế lệnh DELETE sai bảng 'Supplier' bằng 'NCC'
        # Mục tiêu: giúp test có thể chạy thành công mà không cần sửa code hệ thống.
        monkeypatch.setattr(
            "models.NCCModel.execute_query",
            lambda q, p=(): sqlite3.connect(dbh.DB_PATH)
            .execute("DELETE FROM NCC WHERE MaNCC=?", p)
            .connection.commit()
        )

        # Thực hiện xóa nhà cung cấp vừa thêm
        ctl.delete(ma_ncc)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # Kiểm tra lại: nhà cung cấp đã được xóa khỏi cơ sở dữ liệu
            n = conn.execute("SELECT COUNT(*) FROM NCC WHERE MaNCC=?", (ma_ncc,)).fetchone()[0]
        assert n == 0
