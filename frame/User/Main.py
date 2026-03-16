from tkinter import *
from tkinter import messagebox
from tkinter.ttk import Combobox, Treeview, Style
from datetime import datetime
from controllers.SanPhamController import SanPhamController
from controllers.HoaDonController import HoaDonController
import re


def gui_main2(window):
    product_controller = SanPhamController()
    bill_controller = HoaDonController()

    frame = Frame(window, bg="white")
    frame.place(x=200, y=0, width=1500, height=1000)

    # Trạng thái bàn
    tables = {}
    table_status = {}  # {B1: "trong"|"phucvu"|"thanhtoan"}
    current_table = StringVar(value="")

    # Khung bên trái: Danh sách bàn
    frame_tables = Frame(frame, bg="white", bd=3, relief="solid")
    frame_tables.place(x=20, y=80, width=250, height=600)

    Label(frame_tables, text="Bàn", font=("Times New Roman", 16, "bold"), bg="white").pack()

    canvas = Canvas(frame_tables)
    scroll_y = Scrollbar(frame_tables, orient="vertical", command=canvas.yview)
    scroll_frame = Frame(canvas, bg="white")

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scroll_y.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll_y.pack(side="right", fill="y")

    def update_table_colors():
        for tb, btn in tables.items():
            if table_status.get(tb) == "phucvu":
                btn.config(text=tb, bg="green", fg="white")
            elif table_status.get(tb) == "thanhtoan":
                btn.config(text=tb, bg="lightblue", fg="black")
            else:
                btn.config(text=tb, bg="white", fg="black")

    def select_table(tb):
        current_table.set(tb)
        if table_status.get(tb) == "trong":
            table_status[tb] = "phucvu"
        elif table_status.get(tb) == "phucvu":
            table_status[tb] = "trong"
        update_table_colors()
        load_table_items()

    for i in range(1, 22):
        tb = f"B{i}"
        btn = Button(
            scroll_frame,
            text=tb,
            width=8,
            height=3,
            command=lambda t=tb: select_table(t)
        )
        btn.grid(row=(i - 1) // 3, column=(i - 1) % 3, padx=5, pady=5)
        tables[tb] = btn
        table_status[tb] = "trong"

    # Chú thích
    Label(frame, text="Trống", bg="white").place(x=30, y=700)
    Label(frame, text="Đang phục vụ", bg="green", fg="white").place(x=100, y=700)
    Label(frame, text="Đã thanh toán", bg="lightblue").place(x=250, y=700)

    # ==================== KHUNG THỰC ĐƠN ====================
    frame_menu = Frame(frame, bg="#e6f0ff", bd=3, relief="solid")
    frame_menu.place(x=300, y=80, width=500, height=600)

    Label(frame_menu, text="Thực đơn", font=("Times New Roman", 16, "bold"), bg="#e6f0ff").pack(pady=10)

    # ---- Tên khách hàng ----
    Label(frame_menu, text="Tên khách:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=220)
    entry_customer = Entry(frame_menu, width=30)
    entry_customer.place(x=150, y=220)

    # ---- Loại sản phẩm ----
    Label(frame_menu, text="Loại:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=60)
    cb_loai = Combobox(frame_menu, state="readonly", width=25)
    cb_loai.place(x=150, y=60)

    # ---- Menu món ----
    Label(frame_menu, text="Menu:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=100)
    cb_menu = Combobox(frame_menu, state="readonly", width=25)
    cb_menu.place(x=150, y=100)

    # ---- Giá ----
    Label(frame_menu, text="Giá:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=140)
    lbl_price = Label(frame_menu, text="0 đ", font=("Times New Roman", 13, "bold"), fg="green", bg="#e6f0ff")
    lbl_price.place(x=150, y=140)

    # ---- Số lượng ----
    Label(frame_menu, text="Số lượng:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=180)
    qty_var = IntVar(value=1)
    btn_minus = Button(frame_menu, text="-", command=lambda: qty_var.set(max(1, qty_var.get() - 1)))
    btn_minus.place(x=150, y=180)
    entry_qty = Entry(frame_menu, textvariable=qty_var, width=5, justify="center")
    entry_qty.place(x=190, y=180)
    btn_plus = Button(frame_menu, text="+", command=lambda: qty_var.set(qty_var.get() + 1))
    btn_plus.place(x=250, y=180)

    # ---- Ghi chú ----
    Label(frame_menu, text="Ghi chú:", font=("Times New Roman", 13), bg="#e6f0ff").place(x=20, y=260)
    entry_note = Entry(frame_menu, width=30)
    entry_note.place(x=150, y=260)

    # ---- Nút thêm món ----
    btn_add = Button(frame_menu, text="Thêm", bg="lightgreen", width=15, command=lambda: add_item())
    btn_add.place(x=180, y=290)

    # Nút xóa món
    btn_delete = Button(frame_menu, text="Xóa món", bg="lightcoral", width=15, command=lambda: delete_item())
    btn_delete.place(x=180, y=330)

    # ==================== KHUNG HÓA ĐƠN ====================
    frame_bill = Frame(frame, bg="white", bd=3, relief="solid")
    frame_bill.place(x=820, y=80, width=500, height=600)

    lbl_table = Label(frame_bill, text="Bàn đang chọn: ---", font=("Times New Roman", 15, "bold"), bg="white")
    lbl_table.pack()

    columns = ("TenSP", "SoLuong", "Gia", "ThanhTien")
    tree = Treeview(frame_bill, columns=columns, show="headings")
    tree.heading("TenSP", text="Tên món")
    tree.heading("SoLuong", text="Số lượng")
    tree.heading("Gia", text="Đơn giá")
    tree.heading("ThanhTien", text="Thành tiền")

    tree.column("TenSP", width=200, anchor="w")
    tree.column("SoLuong", width=80, anchor="center")
    tree.column("Gia", width=100, anchor="e")
    tree.column("ThanhTien", width=120, anchor="e")
    tree.pack(fill=BOTH, expand=True)

    lbl_total = Label(frame_bill, text="Tổng cộng: 0 đ", font=("Times New Roman", 15, "bold"), fg="green", bg="white")
    lbl_total.pack()

    btn_pay = Button(frame_bill, text="THANH TOÁN VÀ IN HÓA ĐƠN", bg="lightgreen",
                     font=("Times New Roman", 13, "bold"), command=lambda: pay_bill())
    btn_pay.pack(pady=10)

    # ==================== XỬ LÝ DỮ LIỆU ====================
    menu_items = {}  # {table: [(TenSP, SoLuong, Gia, ThanhTien)]}

    def load_categories():
        loais = product_controller.get_categories()
        cb_loai["values"] = loais
        if loais:
            cb_loai.current(0)
            load_menu_items()

    def load_menu_items(event=None):
        loai = cb_loai.get()
        items = product_controller.get_products_by_category(loai)
        cb_menu["values"] = [sp.TenSP for sp in items]
        if items:
            cb_menu.current(0)
            update_price()

    def update_price(event=None):
        ten = cb_menu.get()
        sp = product_controller.find_by_name(ten)
        if sp:
            lbl_price.config(text=f"{sp.Gia:,} đ")

    cb_loai.bind("<<ComboboxSelected>>", load_menu_items)
    cb_menu.bind("<<ComboboxSelected>>", update_price)

    def add_item():
        tb = current_table.get()
        if not tb:
            messagebox.showwarning("Chưa chọn bàn", "Vui lòng chọn bàn trước khi thêm món")
            return
        ten = cb_menu.get()
        if not re.match(r'^[a-zA-ZÀ-ỹ\s]+$', ten, re.UNICODE):
            messagebox.showwarning("Dữ liệu không hợp lệ", "Họ tên chỉ được chứa chữ cái và khoảng trắng!")
            return
        sp = product_controller.find_by_name(ten)
        if not sp:
            return
        soluong = qty_var.get()
        if soluong <=0:
            messagebox.showerror("Lỗi", "Số lượng phải lớn hơn 0")
            return
        gia = sp.Gia
        thanhtien = gia * soluong

        if tb not in menu_items:
            menu_items[tb] = []
        menu_items[tb].append((ten, soluong, gia, thanhtien))
        load_table_items()

    def delete_item():
        tb = current_table.get()
        if not tb:
            messagebox.showwarning("Chưa chọn bàn", "Vui lòng chọn bàn trước khi xóa món")
            return

        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn món", "Vui lòng chọn món cần xóa trong danh sách")
            return

        # Lấy tên món từ dòng được chọn
        item = tree.item(selected[0])["values"]
        ten_mon = item[0]

        # Xóa món trong danh sách lưu tạm (menu_items)
        if tb in menu_items:
            menu_items[tb] = [m for m in menu_items[tb] if m[0] != ten_mon]

        # Cập nhật lại giao diện
        load_table_items()
        messagebox.showinfo("Xóa món", f"Đã xóa món '{ten_mon}' khỏi bàn {tb}")

    def load_table_items():
        tb = current_table.get()
        lbl_table.config(text=f"Bàn đang chọn: {tb}")
        tree.delete(*tree.get_children())
        tong = 0
        for item in menu_items.get(tb, []):
            tree.insert("", "end", values=item)
            tong += item[3]
        lbl_total.config(text=f"Tổng cộng: {tong:,} đ")

        # Nếu chọn lại thành bàn trống thì xóa món đang có trong hóa đơn
        if table_status.get(tb) == "trong":
            menu_items[tb] = []

    def pay_bill():
        ten_kh = entry_customer.get().strip()
        if not ten_kh:
            messagebox.showwarning("Lỗi", "Vui lòng nhập tên khách hàng!")
            return
        tb = current_table.get()
        if not tb or tb not in menu_items or not menu_items[tb]:
            messagebox.showwarning("Lỗi", "Không có món để thanh toán")
            return
        if not messagebox.askyesno("Xác nhận", f"Thanh toán cho khách {ten_kh}?"):
            return

        # Tạo hóa đơn
        MaHD = int(datetime.now().timestamp())
        Ngay = datetime.now().strftime("%d-%m-%Y")
        VAT = 0
        Tong = sum(item[3] for item in menu_items[tb])

        # Lưu vào bảng HoaDon
        bill_controller.add_bill(MaHD=MaHD, TenKH=ten_kh, Ngay=Ngay, Tong=Tong, VAT=VAT)


        # Lưu chi tiết hóa đơn
        for ten, sl, gia, tt in menu_items[tb]:
            sp = product_controller.find_by_name(ten)
            bill_controller.add_bill_detail(
                MaHD=MaHD,
                MaSP=sp.MaSP,
                TenSP=sp.TenSP,
                SoLuong=sl,
                Gia=gia,
                Ngay=Ngay,
                Tong=tt
            )

        table_status[tb] = "thanhtoan"
        update_table_colors()
        messagebox.showinfo("Thành công", f"Thanh toán thành công cho {ten_kh} (bàn {tb})")

        # Reset dữ liệu
        menu_items[tb] = []
        load_table_items()
        entry_customer.delete(0, END)

    load_categories()
    update_table_colors()
    return frame
