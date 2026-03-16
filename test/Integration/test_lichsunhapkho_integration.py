import sqlite3
import pytest
from controllers.LichSuNhapKhoController import LichSuNhapKhoController
import database.db_connect as dbh


@pytest.mark.describe("LichSuNhapKhoController Integration Test (DB thật)")
class TestLichSuNhapKhoIntegration:
    def setup_method(self):
        # Kết nối CSDL thực và đảm bảo bảng, dữ liệu test tồn tại
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # Tạo bảng NCC nếu chưa có (bảng Nhà cung cấp)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS NCC (
                    MaNCC TEXT PRIMARY KEY,
                    TenNCC TEXT,
                    SDT TEXT
                )
            """)
            # Tạo bảng Kho nếu chưa có (bảng nguyên liệu trong kho)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS Kho (
                    MaNL   TEXT PRIMARY KEY,
                    TenNL  TEXT,
                    MaNCC  TEXT,
                    GiaNhap REAL,
                    SoLuong INTEGER
                )
            """)
            # Tạo bảng LichSuNhapKho nếu chưa có (ghi nhận các lần nhập hàng)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS LichSuNhapKho (
                    MaPN   TEXT,
                    MaNCC  TEXT,
                    MaNL   TEXT
                )
            """)
            # Kiểm tra và bổ sung các cột còn thiếu trong bảng LichSuNhapKho
            cols = {r[1] for r in conn.execute("PRAGMA table_info(LichSuNhapKho)").fetchall()}
            if "SoLuong" not in cols:
                conn.execute("ALTER TABLE LichSuNhapKho ADD COLUMN SoLuong INTEGER")
            if "GiaNhap" not in cols:
                conn.execute("ALTER TABLE LichSuNhapKho ADD COLUMN GiaNhap REAL")
            if "Ngay" not in cols:
                conn.execute("ALTER TABLE LichSuNhapKho ADD COLUMN Ngay TEXT")

            # Dọn dữ liệu test cũ (nếu có)
            conn.execute("DELETE FROM LichSuNhapKho WHERE MaNCC LIKE 'TEST_%' OR MaNL LIKE 'TEST_%'")
            conn.execute("DELETE FROM Kho WHERE MaNL LIKE 'TEST_%'")

            # Đảm bảo có sẵn nhà cung cấp test
            conn.execute("INSERT OR IGNORE INTO NCC (MaNCC, TenNCC, SDT) VALUES ('TEST_SUP','NCC Test','000')")

            # Đảm bảo có nguyên liệu test trong kho
            conn.execute("""
                INSERT OR IGNORE INTO Kho (MaNL, TenNL, MaNCC, GiaNhap, SoLuong)
                VALUES ('TEST_NL01', 'NL Test', 'TEST_SUP', 10000, 0)
            """)
            conn.commit()

    def test_nhap_hang_creates_history_and_updates_stock(self):
        # Kiểm thử việc nhập hàng: phải ghi lịch sử và tăng số lượng kho
        ctl = LichSuNhapKhoController()
        ma_ncc = "TEST_SUP"
        ma_nl = "TEST_NL01"

        # Gọi đúng thứ tự tham số theo định nghĩa hiện tại của controller:
        # (MaNL, MaNCC, SoLuong, GiaNhap, Ngay)
        ctl.nhap_hang(ma_nl, ma_ncc, 10, 20000, "2025-09-30")

        # Kiểm tra xem lịch sử nhập kho có được ghi lại hay không
        with sqlite3.connect(dbh.DB_PATH) as conn:
            row = conn.execute(
                "SELECT MaNL, MaNCC, SoLuong, GiaNhap, Ngay FROM LichSuNhapKho WHERE MaNL=? ORDER BY rowid DESC LIMIT 1",
                (ma_nl,),
            ).fetchone()
        assert row is not None, "Lịch sử nhập kho chưa được tạo"
        assert row[0] == ma_nl and row[1] == ma_ncc and row[2] == 10

        # Kiểm tra tồn kho có được cập nhật tăng đúng số lượng
        with sqlite3.connect(dbh.DB_PATH) as conn:
            stock = conn.execute("SELECT SoLuong FROM Kho WHERE MaNL=?", (ma_nl,)).fetchone()
        assert stock is not None and stock[0] >= 10, "Tồn kho chưa được cập nhật"
