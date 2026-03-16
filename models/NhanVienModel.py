from database.db_connect import execute_query, fetch_query

class NhanVien:
    def __init__(self, MaNV, Ten, Email, ChucVu, NgaySinh):
        self.MaNV = MaNV
        self.Ten = Ten
        self.Email = Email
        self.ChucVu = ChucVu
        self.NgaySinh = NgaySinh

    @staticmethod
    def get_all():
        employees = fetch_query("SELECT MaNV, Ten, Email, ChucVu, NgaySinh FROM NhanVien")
        return [NhanVien(*emp) for emp in employees]

    @staticmethod
    def create(MaNV, Ten, Email, ChucVu, NgaySinh):
        execute_query(
            "INSERT INTO NhanVien (MaNV, Ten, Email, ChucVu, NgaySinh) VALUES (?, ?, ?, ?, ?)",
            (MaNV, Ten, Email, ChucVu, NgaySinh)
        )

    @staticmethod
    def find_by_id(MaNV):
        result = fetch_query("SELECT MaNV, Ten, Email, ChucVu, NgaySinh FROM NhanVien WHERE MaNV = ?", (MaNV,))
        return NhanVien(*result[0]) if result else None

    @staticmethod
    def find_by_name(Ten):
        result = fetch_query("SELECT MaNV, Ten, Email, ChucVu, NgaySinh FROM NhanVien WHERE Ten LIKE ?", (f"%{Ten}%",))
        return [NhanVien(*row) for row in result] if result else []

    @staticmethod
    def update(MaNV, Ten, Email, ChucVu, NgaySinh):
        execute_query(
            "UPDATE NhanVien SET Ten=?, Email=?, ChucVu=?, NgaySinh=? WHERE MaNV=?",
            (Ten, Email, ChucVu, NgaySinh, MaNV)
        )

    @staticmethod
    def delete(MaNV):
        execute_query("DELETE FROM NhanVien WHERE MaNV=?", (MaNV,))

    @staticmethod
    def load_NV():
        result = fetch_query("SELECT MaNV, Ten FROM NhanVien")
        return {row[1]: row[0] for row in result}
