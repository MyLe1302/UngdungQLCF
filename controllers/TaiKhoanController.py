from models.TaiKhoanModel import TaiKhoan

class TaiKhoanController:
    def __init__(self):
        pass

    def exist(self, ID):
        return bool(TaiKhoan.find_by_id(ID))

    def add(self, ID, HoTen, TenDangNhap, MatKhau, Email, Role):
        if self.exist_by_username(TenDangNhap):
            print("Tên tài khoản đã tồn tài!")
            return
        TaiKhoan.create(ID, HoTen, TenDangNhap, MatKhau, Email, Role)

    def edit(self, ID,  HoTen, TenDangNhap, MatKhau, Email, Role,):
        TaiKhoan.update(ID, HoTen, TenDangNhap, MatKhau, Email, Role)

    def load(self):
        return TaiKhoan.get_all()

    def search_by_username(self, TenDangNhap):
        return TaiKhoan.find_by_username(TenDangNhap)

    def exist_by_username(self, TenTaiKhoan):
        return bool(TaiKhoan.find_by_username(TenTaiKhoan))

    def delete(self, ID):
        TaiKhoan.delete(ID)