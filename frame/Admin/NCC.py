from tkinter import *
from tkinter import messagebox
from tkinter.ttk import Treeview, Style, Scrollbar
import tkinter as tk
import csv
from tkinter import filedialog
import re

from controllers.NCCController import NCCController

def gui_ncc(window):

    controller = NCCController()
    editing = tk.BooleanVar(value=False)

    def load_data():
        tree.delete(*tree.get_children())
        suppliers = controller.load()
        for supplier in suppliers:
            tree.insert("", "end", values=(supplier.MaNCC, supplier.TenNCC, supplier.SDT))

    def enable(state: bool):
        entry_id.config(state="normal" if state else "disabled")
        entry_name.config(state="normal" if state else "disabled")
        entry_phone.config(state="normal" if state else "disabled")

    def reset_fields():
        entry_id.delete(0, tk.END)
        entry_name.delete(0, tk.END)
        entry_phone.delete(0, tk.END)

    def add():
        editing.set(False)
        reset_fields()
        enable(True)
        entry_id.focus_set()

    def edit():
        selected_item = tree.selection()
        if selected_item:
            item_values = tree.item(selected_item)['values']
            reset_fields()
            entry_id.insert(0, item_values[0])
            entry_name.insert(0, item_values[1])
            entry_phone.insert(0, item_values[2])
            editing.set(True)
            enable(True)
        else:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một nhà cung cấp để sửa!")

    def save():
        MaNCC = entry_id.get().strip()
        TenNCC = entry_name.get().strip()
        SDT = entry_phone.get().strip()
        if not MaNCC or not TenNCC or not SDT:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        if not re.match(r'^[a-zA-ZÀ-ỹ0-9\s]+$', MaNCC, re.UNICODE):
            messagebox.showwarning("Lỗi", "Mã NCC chỉ được sử dụng chữ và số")

        # Validation cho TenNCC: chỉ chữ cái (bao gồm dấu tiếng Việt) và khoảng trắng
        if not re.match(r'^[a-zA-ZÀ-ỹ\s]+$', TenNCC, re.UNICODE):
            messagebox.showwarning("Dữ liệu không hợp lệ", "Tên nhà cung cấp chỉ được chứa chữ cái và khoảng trắng!")
            return

        # Validation cho SDT: chỉ số, không quá 10 chữ số
        if not re.match(r'^0\d{9}$', SDT):
            messagebox.showwarning("Dữ liệu không hợp lệ", "Số điện thoại chỉ được chứa số và không quá 10 chữ số!")
            return

        try:
            if editing.get():
                controller.edit(MaNCC, TenNCC, SDT)
                messagebox.showinfo("Thông báo", "Cập nhật nhà cung cấp thành công!")
            else:
                if controller.exist(MaNCC):
                    messagebox.showerror("Lỗi", "Mã nhà cung cấp đã tồn tại!")
                    return
                controller.add(MaNCC, TenNCC, SDT)
                messagebox.showinfo("Thông báo", "Thêm nhà cung cấp thành công!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu: {e}")
            return

        reset_fields()
        enable(False)
        load_data()

    def delete():
        selected_item = tree.selection()
        if selected_item:
            MaNCC = tree.item(selected_item)['values'][0]
            if messagebox.askyesno("Xác nhận", f"Xóa nhà cung cấp mã {MaNCC}?"):
                try:
                    controller.delete(MaNCC)
                    messagebox.showinfo("Thông báo", "Xóa nhà cung cấp thành công!")
                    load_data()
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Không thể xóa: {e}")
        else:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một nhà cung cấp để xóa!")

    def search():
        name = entry_search.get().strip()
        tree.delete(*tree.get_children())
        suppliers = controller.search(name)
        if suppliers:
            for supplier in suppliers:
                tree.insert("", "end", values=(supplier.MaNCC, supplier.TenNCC, supplier.SDT))
        else:
            messagebox.showinfo("Kết quả", "Không tìm thấy nhà cung cấp!")

    def export():
        path = filedialog.asksaveasfilename(
            title="Xuất CSV",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["Mã NCC", "Tên nhà cung cấp", "SĐT"])
                for iid in tree.get_children():
                    w.writerow(tree.item(iid)["values"])
            messagebox.showinfo("Xuất", "Đã xuất danh sách ra CSV.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Xuất thất bại: {e}")

    #frame
    frame = Frame(window, bg="white")
    frame_list = Frame(frame, bg="white", bd=3, relief="solid")

    frame.place(x=200, y=0, width=1500, height=1000)
    frame_list.place(x=30, y=400, width=1270, height=370)
#buttons
    btn_add = Button(frame, text="Thêm", width=15, height=2, command=add)
    btn_edit = Button(frame, text="Sửa", width=15, height=2, command=edit)
    btn_del = Button(frame, text="Xóa", width=15, height=2, command=delete)
    btn_save = Button(frame, text="Lưu", width=15, height=2, command=save)
    btn_export = Button(frame, text="Xuất", width=15, height=2, command=export)

    btn_add.place(x=30, y=100)
    btn_edit.place(x=180, y=100)
    btn_del.place(x=330, y=100)
    btn_save.place(x=480, y=100)
    btn_export.place(x=630, y=100)
#...
    entry_search = Entry(frame, width=50)
    btn_search = Button(frame, text="Tìm", width=12, height=2, command=search)
    entry_search.place(x=850, y=100, height=40)
    btn_search.place(x=1200, y=100)

#Label
    label_1 = Label(frame, text="Quản Lý Nhà Cung Cấp", font=("Times New Roman", 20, "bold"), fg="#000000", bg="white")
    label_1.place(x=30, y=25)

    Label(frame, text="Mã cung cấp", font=("Times New Roman", 14), bg="white").place(x=30, y=170)
    entry_id = Entry(frame, width=28)
    entry_id.place(x=30, y=200, height=25)

    Label(frame, text="Tên nhà cung cấp", font=("Times New Roman", 14), bg="white").place(x=300, y=170)
    entry_name = Entry(frame, width=28)
    entry_name.place(x=300, y=200, height=25)

    Label(frame, text="Số điện thoại", font=("Times New Roman", 14), bg="white").place(x=30, y=260)
    entry_phone = Entry(frame, width=28)
    entry_phone.place(x=30, y=290, height=25)


    # Bảng (thêm scrollbar để tránh lệch khi dữ liệu nhiều)
    style = Style()
    style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))

    columns = ("MaNCC", "TenNCC", "SDT")
    tree = Treeview(frame_list, columns=columns, show="headings")

    tree.heading("MaNCC", text="Mã NCC")
    tree.heading("TenNCC", text="Tên nhà cung cấp")
    tree.heading("SDT", text="SĐT")

    tree.column("MaNCC", width=150, anchor="center")
    tree.column("TenNCC", width=500, anchor="w")
    tree.column("SDT", width=200, anchor="center")

    # Thêm scrollbar vertical
    scrollbar = Scrollbar(frame_list)
    scrollbar.pack(side=RIGHT, fill=Y)
    tree.config(yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)

    tree.pack(fill=BOTH, expand=True)

    load_data()
    enable(False)

    return frame