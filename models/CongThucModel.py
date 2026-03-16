from database.db_connect import fetch_query, execute_query

class CongThuc:
    def __init__(self, MaSP, MaNL, TenNL, SoLuongCan):
        self.MaSP = MaSP
        self.MaNL = MaNL
        self.TenNL = TenNL
        self.SoLuongCan = float(SoLuongCan)

    @staticmethod
    def _row_to_obj(row):
        return CongThuc(row[0], row[1], row[2], row[3])

    @staticmethod
    def create(MaSP, MaNL, TenNL, SoLuongCan):
        execute_query(
            "INSERT INTO CongThuc (MaSP, MaNL, TenNL, SoLuongCan) VALUES (?, ?, ?, ?)",
            (MaSP, MaNL, TenNL, SoLuongCan)
        )

    @staticmethod
    def get_by_sp(MaSP):
        result = fetch_query(
            "SELECT MaNL, TenNL, SoLuongCan FROM CongThuc WHERE MaSP = ?",
            (MaSP,)
        )
        return [(row[0], row[1], row[2]) for row in result] if result else []

    @staticmethod
    def update_so_luong(MaSP, MaNL, SoLuongCan):
        execute_query(
            "UPDATE CongThuc SET SoLuongCan=? WHERE MaSP=? AND MaNL=?",
            (SoLuongCan, MaSP, MaNL)
        )

    @staticmethod
    def delete(MaSP, MaNL):
        execute_query(
            "DELETE FROM CongThuc WHERE MaSP=? AND MaNL=?",
            (MaSP, MaNL)
        )
