import sqlite3
from database.db_connect import execute_query, fetch_query
from datetime import datetime

class Luong:
    def __init__(self, MaNV, Ngay, NgayCong, VAT=0, TongLuong=0):
        self.MaNV = MaNV
        self.Ngay = Ngay
        self.NgayCong = NgayCong
        self.VAT = VAT
        self.TongLuong = TongLuong

    #Chấm công tự động khi nhân viên đăng nhập
    @staticmethod
    def cham_cong(maNV):
        ngay = datetime.now().strftime("%d-%m-%Y")

        # kiểm tra đã chấm công hôm nay chưa
        result = fetch_query("SELECT 1 FROM Luong WHERE MaNV=? AND Ngay=?", (maNV, ngay))
        if not result:
            execute_query("INSERT INTO Luong (MaNV, Ngay, NgayCong, VAT, TongLuong) VALUES (?, ?, 1, 0, 0)", (maNV, ngay))
            return True
        return False

    #Tính tổng lương theo tháng hiện tại
    @staticmethod
    def tinh_luong_theo_thang(maNV, muc_luong_ngay=300000):
        # Lấy tháng-năm hiện tại (ví dụ: "10-2025")
        thang = datetime.now().strftime("%m-%Y")

        result = fetch_query("""
            SELECT SUM(NgayCong)
            FROM Luong
            WHERE MaNV=? AND substr(Ngay, 4) = ?
        """, (maNV, thang))

        # Nếu không có bản ghi => 0
        so_ngay_cong = result[0][0] if result and result[0][0] else 0
        tong_luong = so_ngay_cong * muc_luong_ngay
        return so_ngay_cong, tong_luong

    @staticmethod
    def get_all():
        rows = fetch_query("SELECT MaNV, Ngay, NgayCong, VAT, TongLuong FROM Luong")
        return [Luong(*row) for row in rows]
