import tkinter as tk
from tkinter import messagebox
from tkinter.ttk import Treeview, Style, Combobox
import re
from controllers.NhanVienController import NhanVienController
from models.LuongModel import Luong
from datetime import datetime
from database.db_connect import execute_query, fetch_query


def gui_employees(window):
    controller = NhanVienController()
    editing = tk.BooleanVar(value=False)

    def load_data():
        tree.delete(*tree.get_children())
        for nv in controller.load():
            tree.insert("", "end", values=(nv.MaNV, nv.Ten, nv.Email, nv.ChucVu, nv.NgaySinh))

    def enable(state):
        entry_id.config(state="normal" if state else "disabled")
        entry_name.config(state="normal" if state else "disabled")
        entry_email.config(state="normal" if state else "disabled")
        cb_role.config(state="readonly" if state else "disabled")
        entry_birthday.config(state="normal" if state else "disabled")

    def reset_fields():
        entry_id.delete(0, tk.END)
        entry_name.delete(0, tk.END)
        entry_email.delete(0, tk.END)
        cb_role.set("")
        entry_birthday.delete(0, tk.END)

    def add():
        editing.set(False)
        reset_fields()
        enable(True)

    def edit():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn nhân viên để sửa!")
            return
        item_values = tree.item(selected_item)["values"]
        reset_fields()
        entry_id.insert(0, item_values[0])
        entry_name.insert(0, item_values[1])
        entry_email.insert(0, item_values[2])
        cb_role.set(item_values[3])
        entry_birthday.insert(0, item_values[4])
        editing.set(True)
        enable(True)

    def save():
        MaNV = entry_id.get().strip()
        Ten = entry_name.get().strip()
        Email = entry_email.get().strip()
        ChucVu = cb_role.get().strip()
        NgaySinh = entry_birthday.get().strip()

        if not MaNV or not Ten or not Email or not ChucVu or not NgaySinh:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        if not re.match(r'^[a-zA-ZÀ-ỹ0-9\s]+$', Ten, re.UNICODE):
            messagebox.showwarning("Lỗi", "Tên nhân sự chỉ được chứa chữ, số và khoảng trắng, không có ký tự đặc biệt!")
            return

        if not re.match(r"[^@]+@gmail\.com$", Email):
            messagebox.showerror("Lỗi", "Email phải có định dạng hợp lệ!")
            return

        if editing.get():
            controller.edit(MaNV, Ten, Email, ChucVu, NgaySinh)
            messagebox.showinfo("Thông báo", "Cập nhật nhân viên thành công!")
        else:
            if controller.exist(MaNV):
                messagebox.showerror("Lỗi", "Mã nhân viên đã tồn tại!")
                return
            controller.add(MaNV, Ten, Email, ChucVu, NgaySinh)
            messagebox.showinfo("Thông báo", "Thêm nhân viên thành công!")

        load_data()
        enable(False)

    def delete():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn nhân viên để xóa!")
            return
        MaNV = tree.item(selected_item)["values"][0]
        controller.delete(MaNV)
        messagebox.showinfo("Thông báo", "Xóa nhân viên thành công!")
        load_data()

    def search():
        name = entry_search.get().strip()
        tree.delete(*tree.get_children())
        results = controller.search(name)
        if not results:
            messagebox.showinfo("Kết quả", "Không tìm thấy nhân viên!")
            return
        for nv in results:
            tree.insert("", "end", values=(nv.MaNV, nv.Ten, nv.Email, nv.ChucVu, nv.NgaySinh))

    def show_salary_popup(MaNV, Ten):
        popup = tk.Toplevel(window)
        popup.title(f"Lương của {Ten}")
        popup.geometry("750x550")
        popup.config(bg="white")

        tk.Label(popup, text=f"Lương của {Ten}", font=("Times New Roman", 18, "bold"), bg="white").pack(pady=10)

        columns = ("Ngay", "NgayCong", "VAT", "TongLuong")
        tree_salary = Treeview(popup, columns=columns, show="headings")

        for col in columns:
            tree_salary.heading(col, text=col)
            tree_salary.column(col, width=150, anchor="center")

        tree_salary.pack(pady=10, fill=tk.BOTH, expand=True)

        form = tk.Frame(popup, bg="white")
        form.pack(pady=10)

        tk.Label(form, text="Ngày (dd-mm-yyyy):", bg="white").grid(row=0, column=0, padx=5)
        entry_ngay = tk.Entry(form, width=15)
        entry_ngay.insert(0, datetime.now().strftime("%d-%m-%Y"))
        entry_ngay.grid(row=0, column=1)

        tk.Label(form, text="Ngày công:", bg="white").grid(row=0, column=2, padx=5)
        entry_ngaycong = tk.Entry(form, width=10)
        entry_ngaycong.insert(0, "1")
        entry_ngaycong.grid(row=0, column=3)

        tk.Label(form, text="VAT (%):", bg="white").grid(row=1, column=0, padx=5)
        entry_vat = tk.Entry(form, width=10)
        entry_vat.insert(0, "0")
        entry_vat.grid(row=1, column=1)

        tk.Label(form, text="Lương/ngày:", bg="white").grid(row=1, column=2, padx=5)
        entry_luong = tk.Entry(form, width=10)
        entry_luong.insert(0, "300000")
        entry_luong.grid(row=1, column=3)

        def kiem_tra_du_lieu():
            NgayCong_str = entry_ngaycong.get().strip()
            LuongNgay_str = entry_luong.get().strip()
            VAT_str = entry_vat.get().strip()

            if not NgayCong_str or not LuongNgay_str or not VAT_str:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ thông tin lương (Ngày công, Lương/ngày, VAT)!")
                return None

            try:
                NgayCong = int(NgayCong_str)
                LuongNgay = float(LuongNgay_str)
                VAT = float(VAT_str)
            except ValueError:
                messagebox.showerror("Lỗi", "Ngày công, lương và VAT phải là số hợp lệ!")
                return None

            if NgayCong <= 0:
                messagebox.showerror("Lỗi", "Ngày công phải lớn hơn 0!")
                return None
            if LuongNgay <= 0:
                messagebox.showerror("Lỗi", "Lương/ngày phải lớn hơn 0!")
                return None
            if VAT < 0:
                messagebox.showerror("Lỗi", "VAT không được âm!")
                return None

            return NgayCong, LuongNgay, VAT

        def load_salary():
            tree_salary.delete(*tree_salary.get_children())
            rows = Luong.get_all()
            for luong in rows:
                if luong.MaNV == MaNV:
                    VAT_val = getattr(luong, "VAT", 0)
                    TongLuong_val = getattr(luong, "TongLuong", None)
                    if TongLuong_val is None:
                        try:
                            TongLuong_val = luong.NgayCong * 300000
                        except Exception:
                            TongLuong_val = 0
                    tree_salary.insert("", "end", values=(luong.Ngay, luong.NgayCong, VAT_val, f"{TongLuong_val:,.0f}"))

        def add_salary():
            try:
                Ngay = entry_ngay.get().strip()
                if not Ngay:
                    messagebox.showwarning("Cảnh báo", "Vui lòng nhập Ngày!")
                    return

                if not re.match(r"^\d{2}-\d{2}-\d{4}$", Ngay):
                    messagebox.showerror("Lỗi", "Ngày phải có định dạng dd-mm-yyyy!")
                    return

                data = kiem_tra_du_lieu()
                if not data:
                    return

                NgayCong, LuongNgay, VAT = data

                exists = fetch_query("SELECT 1 FROM Luong WHERE MaNV=? AND Ngay=?", (MaNV, Ngay))
                if exists:
                    messagebox.showwarning("Cảnh báo", f"Nhân viên {MaNV} đã có bản ghi lương ngày {Ngay}!")
                    return

                TongLuong = NgayCong * LuongNgay

                execute_query(
                    "INSERT INTO Luong (MaNV, Ngay, NgayCong, VAT, TongLuong) VALUES (?, ?, ?, ?, ?)",
                    (MaNV, Ngay, NgayCong, VAT, TongLuong)
                )

                messagebox.showinfo("Thành công", f"Đã thêm bản ghi lương ngày {Ngay} cho nhân viên {MaNV}!")
                load_salary()

            except Exception as e:
                messagebox.showerror("Lỗi CSDL", f"Không thể thêm lương: {e}")

        def edit_salary():
            sel = tree_salary.selection()
            if not sel:
                messagebox.showwarning("Cảnh báo", "Vui lòng chọn bản ghi để sửa!")
                return

            Ngay = tree_salary.item(sel[0])["values"][0].strip()

            NgayCong_str = entry_ngaycong.get().strip()
            LuongNgay_str = entry_luong.get().strip()
            VAT_str = entry_vat.get().strip()

            if not NgayCong_str or not LuongNgay_str or not VAT_str:
                messagebox.showwarning("Cảnh báo", "Không được để trống Ngày công, Lương/ngày hoặc VAT!")
                return

            try:
                NgayCong = int(NgayCong_str)
                LuongNgay = float(LuongNgay_str)
                VAT = float(VAT_str)
            except ValueError:
                messagebox.showerror("Lỗi", "Ngày công, lương/ngày và VAT phải là số hợp lệ!")
                return

            if NgayCong <= 0:
                messagebox.showerror("Lỗi", "Ngày công phải lớn hơn 0!")
                return
            if LuongNgay <= 0:
                messagebox.showerror("Lỗi", "Lương/ngày phải lớn hơn 0!")
                return
            if VAT < 0:
                messagebox.showerror("Lỗi", "VAT không được âm!")
                return

            TongLuong = NgayCong * LuongNgay

            try:
                execute_query(
                    "UPDATE Luong SET NgayCong=?, VAT=?, TongLuong=? WHERE MaNV=? AND Ngay=?",
                    (NgayCong, VAT, TongLuong, MaNV, Ngay)
                )
                messagebox.showinfo("Thành công", f"Đã cập nhật lương ngày {Ngay} cho nhân viên {MaNV}!")
                load_salary()

            except Exception as e:
                messagebox.showerror("Lỗi CSDL", f"Không thể cập nhật lương: {e}")

        def delete_salary():
            sel = tree_salary.selection()
            if not sel:
                messagebox.showwarning("Cảnh báo", "Vui lòng chọn bản ghi để xóa!")
                return
            for s in sel:
                Ngay = tree_salary.item(s)["values"][0]
                execute_query("DELETE FROM Luong WHERE MaNV=? AND Ngay=?", (MaNV, Ngay))
            messagebox.showinfo("Thành công", "Đã xóa bản ghi lương!")
            load_salary()

        def view_salary_stats():
            SoNgayCong, TongLuong = Luong.tinh_luong_theo_thang(MaNV)
            messagebox.showinfo("Thống kê", f"Số ngày công tháng này: {SoNgayCong}\nTổng lương: {TongLuong:,.0f} VND")

        frame_btn = tk.Frame(popup, bg="white")
        frame_btn.pack(pady=10)
        tk.Button(frame_btn, text="Thêm", bg="#bbf7d0", command=add_salary).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Sửa", bg="#bae6fd", command=edit_salary).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Xóa", bg="#fecaca", command=delete_salary).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Thống kê", bg="#fde68a", command=view_salary_stats).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Thoát", bg="#fca5a5", command=popup.destroy).pack(side="left", padx=10)

        load_salary()

    def open_salary():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn nhân viên cần xem lương!")
            return
        values = tree.item(selected)["values"]
        MaNV, Ten = values[0], values[1]
        show_salary_popup(MaNV, Ten)

    frame = tk.Frame(window, bg="white")
    frame.place(x=200, y=0, width=1500, height=1000)

    btn_add = tk.Button(frame, text="Thêm", width=15, height=2, command=add)
    btn_edit = tk.Button(frame, text="Sửa", width=15, height=2, command=edit)
    btn_del = tk.Button(frame, text="Xóa", width=15, height=2, command=delete)
    btn_save = tk.Button(frame, text="Lưu", width=15, height=2, command=save)
    btn_salary = tk.Button(frame, text="Xem lương", width=15, height=2, command=open_salary)

    btn_add.place(x=30, y=100)
    btn_edit.place(x=180, y=100)
    btn_del.place(x=330, y=100)
    btn_save.place(x=480, y=100)
    btn_salary.place(x=630, y=100)

    entry_search = tk.Entry(frame, width=50)
    btn_search = tk.Button(frame, text="Tìm", width=12, height=2, command=search)
    entry_search.place(x=850, y=100, height=40)
    btn_search.place(x=1200, y=100)

    tk.Label(frame, text="Quản Lý Nhân Viên", font=("Times New Roman", 20, "bold"), fg="#000000", bg="white").place(x=30, y=25)

    tk.Label(frame, text="Mã NV", font=("Times New Roman", 14), bg="white").place(x=30, y=180)
    entry_id = tk.Entry(frame, width=28)
    entry_id.place(x=30, y=210, height=25)

    tk.Label(frame, text="Tên NV", font=("Times New Roman", 14), bg="white").place(x=300, y=180)
    entry_name = tk.Entry(frame, width=28)
    entry_name.place(x=300, y=210, height=25)

    tk.Label(frame, text="Email", font=("Times New Roman", 14), bg="white").place(x=600, y=180)
    entry_email = tk.Entry(frame, width=28)
    entry_email.place(x=600, y=210, height=25)

    tk.Label(frame, text="Chức vụ", font=("Times New Roman", 14), bg="white").place(x=30, y=280)
    cb_role = Combobox(frame, values=["Quản lý", "Nhân viên"], state="readonly")
    cb_role.place(x=30, y=310, width=150, height=25)

    tk.Label(frame, text="Ngày sinh", font=("Times New Roman", 14), bg="white").place(x=300, y=280)
    entry_birthday = tk.Entry(frame, width=20)
    entry_birthday.place(x=300, y=310, height=25)

    style = Style()
    style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))

    columns = ("MaNV", "Ten", "Email", "ChucVu", "NgaySinh")
    tree = Treeview(frame, columns=columns, show="headings")

    for c in columns:
        tree.heading(c, text=c)
        tree.column(c, width=150)

    tree.place(x=30, y=400, width=1270, height=370)

    load_data()
    enable(False)

    return frame
