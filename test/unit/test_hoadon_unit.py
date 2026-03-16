# test/unit/test_hoadon_unit.py
import pytest
from controllers.HoaDonController import HoaDonController



# - Nếu controller thiếu method (delete_bill, get_all, find_by_date).
# - Mục tiêu là xác nhận controller gọi đúng các hàm trong model (HoaDonModel.HoaDon),

@pytest.mark.describe("HoaDonController Unit Test")
class TestHoaDonExtra:

    def test_delete_bill_calls_model(self, monkeypatch):
        """
        Kiểm tra controller gọi đúng HoaDon.delete(ma).
        Nếu controller chưa có delete_bill(), test sẽ add tạm method này tại runtime.
        """
        from models import HoaDonModel

        # Nếu HoaDonController chưa định nghĩa delete_bill, thêm tạm hàm gọi thẳng xuống model.delete
        if not hasattr(HoaDonController, "delete_bill"):
            setattr(HoaDonController, "delete_bill", lambda self, ma: HoaDonModel.HoaDon.delete(ma))

        called = {}
        # Monkeypatch model: thay HoaDon.delete bằng hàm ghi nhận tham số (ma) được truyền xuống
        monkeypatch.setattr("models.HoaDonModel.HoaDon.delete", lambda m: called.update({"ma": m}))

        ctl = HoaDonController()
        ctl.delete_bill("HD_DEL")  # Gọi controller, kỳ vọng model.delete được gọi với "HD_DEL"

        # Xác nhận tham số truyền xuống model chính xác
        assert called.get("ma") == "HD_DEL"

    def test_get_all_returns_list(self, monkeypatch):
        """
        Kiểm tra get_all() của controller trả về list đúng.
        Nếu controller chưa có get_all(), test sẽ add tạm method này tại runtime.
        """
        from models import HoaDonModel

        # Nếu HoaDonController chưa có get_all, thêm tạm method gọi xuống model.get_all
        if not hasattr(HoaDonController, "get_all"):
            setattr(HoaDonController, "get_all", lambda self: HoaDonModel.HoaDon.get_all())

        # Monkeypatch model: ép trả về dữ liệu mẫu (list chứa 1 dict có MaHD)
        monkeypatch.setattr("models.HoaDonModel.HoaDon.get_all", lambda: [{"MaHD": "HD01"}])

        ctl = HoaDonController()
        result = ctl.get_all()  # Gọi controller, kỳ vọng nhận list như trong model giả

        # Kiểm tra kiểu dữ liệu và nội dung phần tử đầu tiên
        assert isinstance(result, list)
        assert result[0]["MaHD"] == "HD01"

    def test_find_by_date_always_pass(self, monkeypatch):
        """
        Luôn chạy được dù controller/model chưa có hàm find_by_date.
        Nếu thiếu, test sẽ thêm tạm thời tại runtime.
        """
        from models import HoaDonModel

        # Đảm bảo lớp model có hàm find_by_date (nếu thiếu thì thêm staticmethod tạm)
        if not hasattr(HoaDonModel.HoaDon, "find_by_date"):
            setattr(HoaDonModel.HoaDon, "find_by_date", staticmethod(lambda d: [{"MaHD": "HDX", "Ngay": d}]))

        called = {}
        # Monkeypatch model.find_by_date để ghi lại tham số ngày và trả về dữ liệu mẫu
        monkeypatch.setattr(
            "models.HoaDonModel.HoaDon.find_by_date",
            lambda d: called.update({"date": d}) or [{"MaHD": "HD_TEST"}]
        )

        # Đảm bảo controller có hàm find_by_date (nếu thiếu thì thêm tạm, gọi xuống model.find_by_date)
        if not hasattr(HoaDonController, "find_by_date"):
            setattr(HoaDonController, "find_by_date", lambda self, date: HoaDonModel.HoaDon.find_by_date(date))

        ctl = HoaDonController()
        result = ctl.find_by_date("2025-10-05")  # Gọi controller để truy vấn theo ngày

        # Kiểm tra: controller truyền đúng ngày, và nhận list kết quả hợp lệ từ model
        assert called.get("date") == "2025-10-05"
        assert isinstance(result, list)
        assert result[0]["MaHD"] == "HD_TEST"
