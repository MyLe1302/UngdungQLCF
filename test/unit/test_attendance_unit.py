# test/unit/test_attendance_unit.py
import re
import pytest
from controllers.AttendanceController import AttendanceController

# Biểu thức chính quy để kiểm tra định dạng ngày (YYYY-MM-DD)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Biểu thức chính quy để kiểm tra định dạng ngày-giờ (YYYY-MM-DD HH:MM:SS)
DT_RE   = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


@pytest.mark.describe("AttendanceController Unit")
class TestAttendanceUnit:
    # ============================ TEST has_checked_in_today ============================
    def test_has_checked_in_today_calls_model(self, monkeypatch):
        # Kiểm tra controller gọi đúng hàm has_checked_in_today() trong model
        called = {}

        class FakeAttendance:
            @staticmethod
            def has_checked_in_today(ma, ymd):
                called["ma"] = ma
                called["ymd"] = ymd
                return True

        # Monkeypatch thay thế class Attendance trong controller bằng bản giả
        monkeypatch.setattr(
            "controllers.AttendanceController.Attendance", FakeAttendance, raising=True
        )

        ctl = AttendanceController()
        ok = ctl.has_checked_in_today("NV01")

        # Kết quả mong đợi: hàm trả True, truyền đúng mã NV và ngày hợp lệ
        assert ok is True
        assert called["ma"] == "NV01"
        assert DATE_RE.match(called["ymd"])

    # ============================ TEST ensure_attendance_after_login ============================
    def test_ensure_after_login_already(self, monkeypatch):
        # Trường hợp nhân viên đã check-in trong ngày → không thêm mới, không gọi verify
        flags = {"verified_called": False, "add_called": False}

        class FakeAttendance:
            @staticmethod
            def has_checked_in_today(ma, ymd): return True
            @staticmethod
            def add(*a, **k): flags["add_called"] = True

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)
        monkeypatch.setattr(
            "controllers.AttendanceController.AttendanceController._verify_face_for_user",
            lambda self, ma: flags.__setitem__("verified_called", True),
            raising=True,
        )

        ctl = AttendanceController()
        status, ts = ctl.ensure_attendance_after_login("NV01")

        # Đã check-in sẵn → status = 'already', không thêm và không verify khuôn mặt
        assert status == "already" and ts is None
        assert flags["verified_called"] is False
        assert flags["add_called"] is False

    def test_ensure_after_login_success(self, monkeypatch):
        # Trường hợp chưa check-in, xác thực khuôn mặt thành công → thêm bản ghi mới
        flags = {"added": None}

        class FakeAttendance:
            @staticmethod
            def has_checked_in_today(ma, ymd): return False
            @staticmethod
            def add(MaNV, ThoiGian, TrangThai, GhiChu):
                flags["added"] = (MaNV, ThoiGian, TrangThai, GhiChu)

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)
        monkeypatch.setattr(
            "controllers.AttendanceController.AttendanceController._verify_face_for_user",
            lambda self, ma: True,
            raising=True,
        )

        ctl = AttendanceController()
        status, ts = ctl.ensure_attendance_after_login("NV02")

        # Kết quả mong đợi: trạng thái "checked", có timestamp đúng định dạng
        assert status == "checked"
        assert ts and DT_RE.match(ts)
        assert flags["added"][0] == "NV02"
        assert flags["added"][2] == "Check-in"
        assert DT_RE.match(flags["added"][1])

    def test_ensure_after_login_verify_fail(self, monkeypatch):
        # Trường hợp xác thực khuôn mặt thất bại → raise RuntimeError
        class FakeAttendance:
            @staticmethod
            def has_checked_in_today(ma, ymd): return False

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)
        monkeypatch.setattr(
            "controllers.AttendanceController.AttendanceController._verify_face_for_user",
            lambda self, ma: False,
            raising=True,
        )

        ctl = AttendanceController()
        with pytest.raises(RuntimeError):
            ctl.ensure_attendance_after_login("NV03")

    # ============================ TEST has_checked_out_today ============================
    def test_has_checked_out_today_calls_model(self, monkeypatch):
        # Kiểm tra controller gọi đúng model.has_status_today() với trạng thái "Check-out"
        called = {}

        class FakeAttendance:
            @staticmethod
            def has_status_today(ma, ymd, status):
                called["ma"] = ma; called["ymd"] = ymd; called["st"] = status
                return False

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)

        ok = AttendanceController().has_checked_out_today("NV01")
        assert ok is False
        assert called["st"] == "Check-out"
        assert DATE_RE.match(called["ymd"])

    # ============================ TEST ensure_checkout_after_logout ============================
    def test_ensure_checkout_already(self, monkeypatch):
        # Trường hợp nhân viên đã checkout trong ngày → không thêm mới
        class FakeAttendance:
            @staticmethod
            def has_status_today(ma, ymd, st):
                # Đã có 'Check-out' trong ngày
                return st == "Check-out"

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)

        ctl = AttendanceController()
        status, ts = ctl.ensure_checkout_after_logout("NV01")
        assert status == "already" and ts is None

    def test_ensure_checkout_no_checkin(self, monkeypatch):
        # Trường hợp chưa check-in mà muốn checkout → trả về 'no_checkin'
        class FakeAttendance:
            @staticmethod
            def has_status_today(ma, ymd, st):
                return False  # Chưa có cả check-in và check-out

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)

        ctl = AttendanceController()
        status, ts = ctl.ensure_checkout_after_logout("NV01")
        assert status == "no_checkin" and ts is None

    def test_ensure_checkout_success(self, monkeypatch):
        # Trường hợp hợp lệ: đã check-in, chưa checkout → thêm bản ghi mới
        flags = {"added": None, "calls": []}

        class FakeAttendance:
            @staticmethod
            def has_status_today(ma, ymd, st):
                # lần 1 hỏi 'Check-out' → False, lần 2 hỏi 'Check-in' → True
                flags["calls"].append(st)
                return st == "Check-in"

            @staticmethod
            def add(MaNV, ThoiGian, TrangThai, GhiChu):
                flags["added"] = (MaNV, ThoiGian, TrangThai, GhiChu)

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)
        monkeypatch.setattr(
            "controllers.AttendanceController.AttendanceController._verify_face_for_user",
            lambda self, ma: True,
            raising=True,
        )

        ctl = AttendanceController()
        status, ts = ctl.ensure_checkout_after_logout("NV05")

        # Đảm bảo gọi đúng thứ tự và thêm bản ghi hợp lệ
        assert flags["calls"] == ["Check-out", "Check-in"]
        assert status == "checked" and ts and DT_RE.match(ts)
        assert flags["added"][0] == "NV05" and flags["added"][2] == "Check-out"

    # ============================ TEST list_today, list_by_employee, delete_record ============================
    def test_list_and_delete_calls_model(self, monkeypatch):
        # Kiểm tra controller gọi đúng các hàm tương ứng trong model
        hits = {"list_today": None, "list_emp": None, "deleted": None}

        class FakeAttendance:
            @staticmethod
            def list_today(ymd):
                hits["list_today"] = ymd
                return ["r1", "r2"]

            @staticmethod
            def list_by_employee(ma):
                hits["list_emp"] = ma
                return ["e1"]

            @staticmethod
            def delete_record(ma, ts):
                hits["deleted"] = (ma, ts)

        monkeypatch.setattr("controllers.AttendanceController.Attendance", FakeAttendance, raising=True)

        ctl = AttendanceController()
        # Kiểm tra gọi hàm liệt kê theo ngày
        assert ctl.list_today("2025-10-05") == ["r1", "r2"]
        # Kiểm tra gọi hàm liệt kê theo mã nhân viên
        assert ctl.list_by_employee("NV07") == ["e1"]
        # Kiểm tra gọi hàm xóa bản ghi chấm công cụ thể
        ctl.delete_record("NV07", "2025-10-05 08:00:00")
        assert hits["deleted"] == ("NV07", "2025-10-05 08:00:00")
