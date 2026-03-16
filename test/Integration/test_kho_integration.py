# test/Integration/test_kho_integration.py
import sqlite3
import pytest
from controllers.KhoController import KhoController
import database.db_connect as dbh


def _has_column(conn, table, col):
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r[1] == col for r in info)  # r[1] = tên cột


def _ensure_kho_schema():
    """
    Đảm bảo tồn tại:
      - Bảng NCC(MaNCC, TenNCC, SDT)
      - Bảng Kho(MaNL, TenNL, MaNCC, GiaNhap, SoLuong)
    Nếu bảng đã có nhưng thiếu cột -> ADD COLUMN.
    """
    with sqlite3.connect(dbh.DB_PATH) as conn:
        # NCC
        conn.execute("""
            CREATE TABLE IF NOT EXISTS NCC (
                MaNCC TEXT PRIMARY KEY,
                TenNCC TEXT,
                SDT   TEXT
            )
        """)

        # Kho
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Kho (
                MaNL TEXT PRIMARY KEY
            )
        """)
        if not _has_column(conn, "Kho", "TenNL"):
            conn.execute("ALTER TABLE Kho ADD COLUMN TenNL TEXT")
        if not _has_column(conn, "Kho", "MaNCC"):
            conn.execute("ALTER TABLE Kho ADD COLUMN MaNCC TEXT")
        if not _has_column(conn, "Kho", "GiaNhap"):
            conn.execute("ALTER TABLE Kho ADD COLUMN GiaNhap REAL")
        if not _has_column(conn, "Kho", "SoLuong"):
            conn.execute("ALTER TABLE Kho ADD COLUMN SoLuong INTEGER")

        conn.commit()


@pytest.mark.describe("KhoController Integration Test (DB thật)")
class TestKhoIntegration:
    @classmethod
    def setup_class(cls):
        # Vá schema trước khi chạy toàn bộ suite này
        _ensure_kho_schema()

    def setup_method(self):
        with sqlite3.connect(dbh.DB_PATH) as conn:
            # Dọn dữ liệu test cũ
            conn.execute("DELETE FROM Kho WHERE MaNL LIKE 'TEST_%'")
            # Đảm bảo có 1 NCC test (khóa ngoại)
            conn.execute("""
                INSERT OR IGNORE INTO NCC (MaNCC, TenNCC, SDT)
                VALUES ('TEST_SUP', 'NCC Test', '000')
            """)
            conn.commit()

    def test_add_edit_delete_material(self):
        ctl = KhoController()
        ma_nl = "TEST_NL01"

        # Thêm nguyên liệu
        ctl.add(ma_nl, "Sữa đặc", "TEST_SUP", 15000, 10)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            row = conn.execute(
                "SELECT TenNL, MaNCC, SoLuong FROM Kho WHERE MaNL=?",
                (ma_nl,)
            ).fetchone()
        assert row == ("Sữa đặc", "TEST_SUP", 10)

        # Sửa nguyên liệu
        ctl.edit(ma_nl, "Sữa tươi", "TEST_SUP", 18000, 20)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            row = conn.execute(
                "SELECT TenNL, SoLuong, GiaNhap FROM Kho WHERE MaNL=?",
                (ma_nl,)
            ).fetchone()
        assert row == ("Sữa tươi", 20, 18000)

        # Xóa nguyên liệu
        ctl.delete(ma_nl)
        with sqlite3.connect(dbh.DB_PATH) as conn:
            n = conn.execute(
                "SELECT COUNT(*) FROM Kho WHERE MaNL=?",
                (ma_nl,)
            ).fetchone()[0]
        assert n == 0
