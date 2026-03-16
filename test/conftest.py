# test/conftest.py
import sys
import os
import sqlite3
from pathlib import Path

# ==== Thêm project root vào PYTHONPATH (fix ModuleNotFoundError: 'database') ====
HERE = Path(__file__).resolve()
CANDIDATES = [
    HERE.parent,               # .../test
    HERE.parent.parent,        # .../QuanLyQuanCafe_26 (inner root)
    HERE.parent.parent.parent  # .../ (outer), phòng khi chạy từ cao hơn 1 cấp
]
for base in CANDIDATES:
    if (base / "database").exists() and (base / "controllers").exists():
        sys.path.insert(0, str(base))
        break

# Sau khi chèn PYTHONPATH, import module database như bình thường
try:
    import database.db_connect as dbh
except Exception:
    # Fallback: nếu vì lý do đặc biệt vẫn chưa import được, tạo DB_PATH dự phòng
    class _DBH:
        pass
    dbh = _DBH()
    # đoán QLCafe.db đặt ở inner root
    guessed_root = HERE.parent.parent
    setattr(dbh, "DB_PATH", os.path.join(str(guessed_root), "QLCafe.db"))


def _get_db_path():
    """Lấy đường dẫn tới file DB (ưu tiên dbh.DB_PATH, fallback bằng QLCafe.db cạnh inner root)."""
    return getattr(
        dbh,
        "DB_PATH",
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "QLCafe.db"),
    )


import pytest


@pytest.fixture(autouse=True, scope="function")
def clean_database():
    """
    Xóa toàn bộ dữ liệu trước và sau mỗi test.
    Đảm bảo commit và đóng kết nối hoàn toàn để tránh lỗi UNIQUE hoặc locked.
    """
    db_path = _get_db_path()
    if not os.path.exists(db_path):
        # Không có DB thì bỏ qua cleanup
        yield
        return

    # ---- Trước mỗi test: dọn sạch dữ liệu ----
    conn = sqlite3.connect(db_path, timeout=10)
    conn.execute("PRAGMA foreign_keys = OFF;")

    tables = [
        "ChiTietHoaDon", "HoaDon", "CongThuc", "LichSuNhapKho",
        "Kho", "SanPham", "Luong", "NhanVien", "TaiKhoan", "NCC"
    ]

    for t in tables:
        try:
            conn.execute(f"DELETE FROM {t};")
        except sqlite3.OperationalError:
            # Bảng có thể không tồn tại tùy DB hiện tại
            pass

    conn.commit()
    conn.execute("VACUUM;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.close()

    # Nhường quyền chạy test
    yield

    # ---- Sau mỗi test: dọn lại cho sạch (idempotent) ----
    conn = sqlite3.connect(db_path, timeout=10)
    conn.execute("PRAGMA foreign_keys = OFF;")
    for t in tables:
        try:
            conn.execute(f"DELETE FROM {t};")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()
