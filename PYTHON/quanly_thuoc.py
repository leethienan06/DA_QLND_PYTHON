import datetime
import os
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox

from DatabaseQLND import get_connection
from ban_hang_khach_hang import BanHangKhachHangMixin
#####
from tien_ich_giao_dien import gan_tien_ich, dinh_dang_vnd, doc_so_vnd, BangDuLieu, phong_to_cua_so
#####

class QuanLyThuoc(BanHangKhachHangMixin):
    def __init__(self, root, quyen="admin", nhanvien=None):
        self.root = root
        self.quyen = quyen
        self.nhanvien = nhanvien
        self.root.title("Quản lý cửa hàng thuốc nông dược")
        self.root.geometry("1200x740")  # kích thước khi bấm khôi phục
        phong_to_cua_so(self.root)
        self.root.config(bg="#BEF0FF")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook.Tab", font=("Times New Roman", 14, "bold"), padding=[25, 10],
                        background="#BEF0FF", foreground="black")
        style.map("TNotebook.Tab", background=[("selected", "#2B7EF3")], expand=[("selected", [1, 1, 1, 0])])
        style.configure("TNotebook", background="#BEF0FF", borderwidth=0)

        menubar = tk.Menu(self.root)

        menu_hethong = tk.Menu(menubar, tearoff=0)
        menu_hethong.add_command(label="Trang chủ", command=self.mo_trang_chu)
        menu_hethong.add_command(label="Đăng xuất", command=self.dang_xuat)
        menubar.add_cascade(label="Hệ thống", menu=menu_hethong)

        menubar.add_command(label="Trợ giúp", command=self.show_help)
        self.root.config(menu=menubar)

        gan_tien_ich(self.root, chat=True)

        tab_control = ttk.Notebook(self.root)
        tab_thuoc = tk.Frame(tab_control, bg="#BEF0FF")
        tab_banhang = tk.Frame(tab_control, bg="#BEF0FF")
        tab_khachhang = tk.Frame(tab_control, bg="#BEF0FF")
        tab_baocao = tk.Frame(tab_control, bg="#BEF0FF")
        tab_nhanvien = tk.Frame(tab_control, bg="#BEF0FF") # <--- Thêm tab nhân viên

        if self.quyen == "admin":
            tab_control.add(tab_thuoc, text="Thuốc")
            tab_control.add(tab_banhang, text="Bán hàng")
            tab_control.add(tab_khachhang, text="Khách hàng")
            tab_control.add(tab_baocao, text="Báo cáo")
            tab_control.add(tab_nhanvien, text="Nhân viên")
        else:
            tab_control.add(tab_banhang, text="Bán hàng")
            tab_control.add(tab_khachhang, text="Khách hàng")
        tab_control.pack(fill="both", expand=True)

        if self.quyen == "admin":
            self.giao_dien_thuoc(tab_thuoc)
            self.giao_dien_ban_hang(tab_banhang)
            self.giao_dien_khach_hang(tab_khachhang)
            self.giao_dien_bao_cao(tab_baocao)
            self.giao_dien_nhan_vien(tab_nhanvien)  # <--- Đảm bảo có dòng này để vẽ bảng nhân viên khi mở tab!
        else:
            self.giao_dien_ban_hang(tab_banhang)
            self.giao_dien_khach_hang(tab_khachhang)

    def giao_dien_thuoc(self, frame_main):
        lbl_title = tk.Label(frame_main, text="QUẢN LÝ THUỐC", font=("Times New Roman", 28, "bold"),
                             bg="#BEF0FF", fg="black")
        lbl_title.pack(pady=10)

        frame_info = tk.LabelFrame(frame_main, text="Nhập thông tin", font=("Times New Roman", 16, "bold"),
                                   bg="#BEF0FF", fg="black", padx=20, pady=20)
        frame_info.place(relx=0.5, rely=0.28, anchor='center', width=950, height=250)

        labels_left = ["Mã sản phẩm:", "Tên Thuốc:", "Mã loại:", "Đơn vị tính:"]
        labels_right = ["Số lượng tồn:", "Đơn giá nhập:", "Đơn giá bán:", "Nhà sản xuất:"]
        self.entries = {}

        for i, text in enumerate(labels_left):
            lbl = tk.Label(frame_info, text=text, font=("Times New Roman", 13, "bold"), bg="#BEF0FF",
                           anchor='e', width=15)
            lbl.grid(row=i, column=0, padx=5, pady=6, sticky="e")
            entry = tk.Entry(frame_info, font=("Times New Roman", 13), justify='center', width=20)
            entry.grid(row=i, column=1, padx=10, pady=6)
            self.entries[text] = entry

        for i, text in enumerate(labels_right):
            lbl = tk.Label(frame_info, text=text, font=("Times New Roman", 13, "bold"), bg="#BEF0FF",
                           anchor='e', width=15)
            lbl.grid(row=i, column=2, padx=5, pady=6, sticky="e")
            entry = tk.Entry(frame_info, font=("Times New Roman", 13), justify='center', width=20)
            entry.grid(row=i, column=3, padx=10, pady=6)
            self.entries[text] = entry

        frame_buttons = tk.Frame(frame_info, bg="#BEF0FF")
        frame_buttons.grid(row=0, column=4, rowspan=4, padx=30, pady=5, sticky="nsew")

        tk.Button(frame_buttons, text="Thêm", width=10, font=("Times New Roman", 13, "bold"),
                  bg="#2B7EF3", fg="white", command=self.them).grid(row=0, column=0, pady=8)
        tk.Button(frame_buttons, text="Sửa", width=10, font=("Times New Roman", 13, "bold"),
                  bg="#2B7EF3", fg="white", command=self.sua).grid(row=1, column=0, pady=8)
        tk.Button(frame_buttons, text="Lưu", width=10, font=("Times New Roman", 13, "bold"),
                  bg="#2B7EF3", fg="white", command=self.luu).grid(row=2, column=0, pady=8)
        tk.Button(frame_buttons, text="Xóa", width=10, font=("Times New Roman", 13, "bold"),
                  bg="#2B7EF3", fg="white", command=self.xoa).grid(row=3, column=0, pady=8)

        columns = ("Mã sản phẩm", "Tên Thuốc", "Mã Loại", "Đơn vị tính", "Số lượng tồn",
                   "Đơn giá nhập", "Đơn giá bán", "Nhà sản xuất")

        frame_table = tk.Frame(frame_main, bg="#7DA6CE")
        frame_table.place(relx=0.5, rely=0.75, anchor='center', width=1200, height=300)

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Times New Roman', 12, 'bold'))
        style.configure("Treeview", font=('Times New Roman', 12), rowheight=25)

        tree_scroll_y = tk.Scrollbar(frame_table, orient="vertical")
        tree_scroll_y.pack(side="right", fill="y")

        self.tree = BangDuLieu(frame_table, columns=columns, yscrollcommand=tree_scroll_y.set, show="headings")
        tree_scroll_y.config(command=self.tree.yview)

        for col in columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=130, anchor="center")

        self.tree.pack(fill="both", expand=True)

        self.load_data()
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def show_help(self):
        help_window = tk.Toplevel(self.root)
        help_window.title("Trợ giúp")
        help_window.geometry("400x295")
        help_window.config(bg="#BEF0FF")
        gan_tien_ich(help_window)
        help_window.resizable(False, False)

        tk.Label(help_window, text="THÔNG TIN LIÊN HỆ", font=("Times New Roman", 18, "bold"),
                 bg="#BEF0FF", fg="blue").pack(pady=15)

        frame_info = tk.Frame(help_window, bg="#BEF0FF")
        frame_info.pack(pady=10)

        rows = [("Địa chỉ:", "Long Xuyên, An Giang"),
                ("Số điện thoại:", "0333399999"),
                ("Email:", "cuahangnongduoc@gmail.com")]
        for i, (k, v) in enumerate(rows):
            tk.Label(frame_info, text=k, font=("Times New Roman", 13, "bold"), bg="#BEF0FF").grid(
                row=i, column=0, sticky="e", padx=10, pady=5)
            tk.Label(frame_info, text=v, font=("Times New Roman", 13), bg="#BEF0FF").grid(
                row=i, column=1, sticky="w")

        tk.Button(help_window, text="Đóng", command=help_window.destroy,
                  font=("Times New Roman", 12, "bold"), bg="#BEF0FF", width=10).pack(pady=15)

    def mo_trang_chu(self):
        duong_dan = r"D:\PYTHON_DOAN\PYTHON\begin.py"

        if not os.path.exists(duong_dan):
            messagebox.showerror("Lỗi", f"Không tìm thấy file:\n{duong_dan}")
            return

        try:
            subprocess.Popen([sys.executable, duong_dan])
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở file:\n{e}")

    def dang_xuat(self):
        from login import Login

        xac_nhan = messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn đăng xuất không?")
        if xac_nhan:
            self.root.destroy()
            root_login = tk.Tk()
            Login(root_login)
            root_login.mainloop()

    KEYS_THUOC = ["Mã sản phẩm:", "Tên Thuốc:", "Mã loại:", "Đơn vị tính:",
                  "Số lượng tồn:", "Đơn giá nhập:", "Đơn giá bán:", "Nhà sản xuất:"]

    def lay_du_lieu_form(self):
        """Đọc form thuốc -> tuple để đưa lên bảng (đơn giá đã định dạng VNĐ). None nếu thiếu/sai dữ liệu."""
        data = [self.entries[k].get().strip() for k in self.KEYS_THUOC]

        if any(v == "" for v in data):
            messagebox.showwarning("Thiếu dữ liệu", "Phải nhập đầy đủ dữ liệu.")
            return None

        try:
            data[5] = dinh_dang_vnd(doc_so_vnd(data[5]))
            data[6] = dinh_dang_vnd(doc_so_vnd(data[6]))
        except ValueError:
            messagebox.showwarning("Sai định dạng",
                                   "Đơn giá nhập / Đơn giá bán phải là số tiền hợp lệ, ví dụ: 25000 hoặc 25.000")
            return None

        return tuple(data)

    def them(self):
        data = self.lay_du_lieu_form()
        if data is None:
            return

        for child in self.tree.get_children():
            values = self.tree.item(child, "values")
            if data[0] == values[0] or data[1].lower() == values[1].lower():
                messagebox.showwarning("Trùng dữ liệu", "Mã sản phẩm hoặc Tên thuốc đã tồn tại.")
                return

        self.tree.insert("", "end", values=data)

        for key in self.entries:
            self.entries[key].delete(0, tk.END)

    def xoa(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Phải chọn 1 dòng để xóa.")
            return
        for item in selected:
            self.tree.delete(item)

    def sua(self):
        self.is_editing = False
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Phải chọn 1 dòng để sửa.")
            return

        item = selected[0]

        new_values = self.lay_du_lieu_form()
        if new_values is None:
            return

        self.tree.item(item, values=new_values)
        messagebox.showinfo("Thành công", "Đã cập nhật dữ liệu.")

    def luu(self):
        conn = get_connection()
        if conn is None:
            messagebox.showerror("Lỗi", "Không thể kết nối MySQL")
            return

        cursor = conn.cursor()

        try:
            tree_data = []
            for child in self.tree.get_children():
                dong = list(self.tree.item(child, "values"))
                dong[5] = doc_so_vnd(dong[5])  # Đơn giá nhập: "25.000 VNĐ" -> 25000
                dong[6] = doc_so_vnd(dong[6])  # Đơn giá bán
                tree_data.append(tuple(dong))

            cursor.execute("SELECT mathuoc FROM thuoc")
            db_data = [row[0] for row in cursor.fetchall()] # type: ignore

            cursor.execute("SELECT DISTINCT mathuoc FROM chitiethd")
            used_data = [row[0] for row in cursor.fetchall()] # type: ignore

            for item in tree_data:
                mathuoc = item[0]

                if mathuoc in db_data:
                    cursor.execute("""UPDATE thuoc SET tenthuoc=%s, maloai=%s, donvitinh=%s, soluongton=%s,
                                      dongianhap=%s, dongiaban=%s, nhasanxuat=%s
                                      WHERE mathuoc=%s""",
                                   (item[1], item[2], item[3], item[4], item[5], item[6], item[7], mathuoc))
                else:
                    cursor.execute("""INSERT INTO thuoc (mathuoc, tenthuoc, maloai, donvitinh, soluongton,
                                      dongianhap, dongiaban, nhasanxuat)
                                      VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""", item)

            tree_codes = [item[0] for item in tree_data]
            for mathuoc in db_data:
                if mathuoc not in tree_codes:
                    if mathuoc in used_data:
                        messagebox.showwarning(
                            "Không thể xóa",
                            f"Mã thuốc {mathuoc} đang được sử dụng trong hóa đơn nên không được phép xóa.")
                        continue
                    cursor.execute("DELETE FROM thuoc WHERE mathuoc=%s", (mathuoc,)) # type: ignore

            conn.commit()
            messagebox.showinfo("Thành công", "Dữ liệu đã được cập nhật vào MySQL.")

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Lỗi", f"Lỗi khi lưu dữ liệu:\n{e}")

        finally:
            conn.close()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")

        entry_keys = [
            "Mã sản phẩm:", "Tên Thuốc:", "Mã loại:", "Đơn vị tính:",
            "Số lượng tồn:", "Đơn giá nhập:", "Đơn giá bán:", "Nhà sản xuất:"
        ]

        for key, val in zip(entry_keys, values):
            if key in ("Đơn giá nhập:", "Đơn giá bán:"):
                try:
                    val = doc_so_vnd(val)
                except ValueError:
                    pass
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, val)

    def load_data(self):
        conn = get_connection()
        if conn is None:
            messagebox.showerror("Lỗi", "Không thể kết nối MySQL")
            return

        cursor = conn.cursor()
        cursor.execute("""SELECT mathuoc, tenthuoc, maloai, donvitinh, soluongton,
                          dongianhap, dongiaban, nhasanxuat FROM thuoc""")
        rows = cursor.fetchall()

        for row in rows:
            row = list(row) # type: ignore
            row[5] = dinh_dang_vnd(row[5])
            row[6] = dinh_dang_vnd(row[6])
            self.tree.insert("", "end", values=row)

        conn.close()

    def giao_dien_bao_cao(self, frame):
        lbl_title = tk.Label(frame, text="QUẢN LÝ BÁO CÁO VÀ THỐNG KÊ", font=("Times New Roman", 28, "bold"),
                             bg="#BEF0FF", fg="black")
        lbl_title.pack(pady=20)

        frame_main = tk.Frame(frame, bg="#BEF0FF", bd=2, relief="ridge")
        frame_main.place(relx=0.5, rely=0.25, anchor="center", width=560, height=180)

        tk.Label(frame_main, text="", bg="#BEF0FF").grid(row=0, column=0, padx=5)
        self.cb_thoigian = ttk.Combobox(frame_main, values=["Hôm nay", "Tháng này", "Quý này", "Năm nay"],
                                        font=("Times New Roman", 13))
        self.cb_thoigian.set("Chọn")
        self.cb_thoigian.grid(row=0, column=1, padx=10, pady=10)

        tk.Button(frame_main, text="Tính", font=("Times New Roman", 13, "bold"), bg="#2B7EF3", fg="white", width=10,
                  height=1, relief="ridge", command=self.tinh_bao_cao).grid(row=0, column=2, padx=10, pady=10)

        frame_dt = tk.Frame(frame_main, bg="#BEF0FF", bd=1, relief="solid")
        frame_dt.grid(row=1, column=0, columnspan=2, padx=20, pady=10, ipadx=20, ipady=10, sticky="w")
        tk.Label(frame_dt, text="Doanh Thu", font=("Times New Roman", 15, "bold"), bg="#BEF0FF").pack()
        self.lbl_doanhthu = tk.Label(frame_dt, text=dinh_dang_vnd(0), font=("Times New Roman", 16, "bold"),
                                     fg="red", bg="#BEF0FF")
        self.lbl_doanhthu.pack()

        frame_ln = tk.Frame(frame_main, bg="#BEF0FF", bd=1, relief="solid")
        frame_ln.grid(row=1, column=2, padx=20, pady=10, ipadx=20, ipady=10, sticky="e")
        tk.Label(frame_ln, text="Lợi Nhuận", font=("Times New Roman", 15, "bold"), bg="#BEF0FF").pack()
        self.lbl_loinhuan = tk.Label(frame_ln, text=dinh_dang_vnd(0), font=("Times New Roman", 16, "bold"),
                                     fg="red", bg="#BEF0FF")
        self.lbl_loinhuan.pack()

        frame_table = tk.Frame(frame, bg="#BEF0FF")
        frame_table.place(relx=0.5, rely=0.65, anchor="center", width=950, height=350)

        columns = ("mahd", "makh", "manv", "ngaylap", "tongtien")
        self.tree_bc = BangDuLieu(frame_table, columns=columns, show="headings", height=8)

        self.tree_bc.heading("mahd", text="Mã HD", anchor="center")
        self.tree_bc.heading("makh", text="Mã khách hàng", anchor="center")
        self.tree_bc.heading("manv", text="Mã nhân viên", anchor="center")
        self.tree_bc.heading("ngaylap", text="Ngày lập", anchor="center")
        self.tree_bc.heading("tongtien", text="Tổng tiền", anchor="center")

        for col, w in zip(columns, [150, 180, 180, 180, 180]):
            self.tree_bc.column(col, width=w, anchor="center")

        self.tree_bc.pack(fill="both", expand=True, padx=10, pady=5)

    def tinh_bao_cao(self):
        conn = get_connection()
        cur = conn.cursor() # type: ignore

        loai = self.cb_thoigian.get()

        today = datetime.date.today()
        if loai == "Hôm nay":
            dk = f"WHERE DATE(ngaylap) = '{today}'"
        elif loai == "Tháng này":
            dk = f"WHERE MONTH(ngaylap) = {today.month} AND YEAR(ngaylap) = {today.year}"
        elif loai == "Quý này":
            quarter = (today.month - 1) // 3 + 1
            dk = f"WHERE QUARTER(ngaylap) = {quarter} AND YEAR(ngaylap) = {today.year}"
        elif loai == "Năm nay":
            dk = f"WHERE YEAR(ngaylap) = {today.year}"
        else:
            dk = ""

        cur.execute(f"SELECT mahd, makh, manv, ngaylap, tongtien FROM hoadon {dk}")
        rows = cur.fetchall()

        for item in self.tree_bc.get_children():
            self.tree_bc.delete(item)
        for r in rows:
            self.tree_bc.insert("", "end", values=(r[0], r[1], r[2], r[3], dinh_dang_vnd(r[4]))) # type: ignore

        cur.execute(f"SELECT SUM(tongtien) FROM hoadon {dk}")
        doanhthu = cur.fetchone()[0] or 0 # type: ignore

        sql_ln = f"""
        SELECT SUM(c.soluong * (t.dongiaban - t.dongianhap)) FROM chitiethd c
        JOIN hoadon h ON c.mahd = h.mahd
        JOIN thuoc t ON c.mathuoc = t.mathuoc {dk}"""
        cur.execute(sql_ln)
        loinhuan = cur.fetchone()[0] or 0 # type: ignore

        self.lbl_doanhthu.config(text=dinh_dang_vnd(doanhthu))
        self.lbl_loinhuan.config(text=dinh_dang_vnd(loinhuan))

        conn.close() # type: ignore

    def giao_dien_nhan_vien(self, frame):
        lbl_title = tk.Label(frame, text="QUẢN LÝ NHÂN VIÊN", font=("Times New Roman", 24, "bold"),
                             bg="#BEF0FF", fg="black")
        lbl_title.pack(pady=10)

        # Khung nhập thông tin nhân viên
        frame_form = tk.LabelFrame(frame, text="Thông tin nhân viên", font=("Times New Roman", 15, "bold"),
                                   bg="#BEF0FF", fg="black", padx=15, pady=10)
        frame_form.place(relx=0.5, rely=0.26, anchor='center', width=980, height=250)

        fields_info = [
            ("Mã NV:", 0, 0), ("Họ tên:", 0, 2),
            ("SĐT:", 1, 0), ("Email:", 1, 2),
            ("Tên đăng nhập:", 2, 0), ("Mật khẩu:", 2, 2),
            ("Vai trò:", 3, 0)
        ]

        self.entries_nv = {}
        for text, r, c in fields_info:
            lbl = tk.Label(frame_form, text=text, font=("Times New Roman", 12, "bold"), bg="#BEF0FF", anchor='e', width=14)
            lbl.grid(row=r, column=c, padx=5, pady=5, sticky="e")
            
            if text == "Vai trò:":
                # Chỉ cho phép chọn quanly hoặc nhanvien, loại bỏ quyền admin
                ent = ttk.Combobox(frame_form, values=["quanly", "nhanvien"], font=("Times New Roman", 12), width=18)
                ent.set("nhanvien")
            else:
                show_char = '*' if text == "Mật khẩu:" else None
                ent = tk.Entry(frame_form, font=("Times New Roman", 12), width=20, show=show_char) # type: ignore
            ent.grid(row=r, column=c+1, padx=5, pady=5, sticky="w")
            self.entries_nv[text] = ent

        # Khung chứa các nút Thêm, Sửa, Xóa, Làm mới
        frame_buttons = tk.Frame(frame_form, bg="#BEF0FF")
        frame_buttons.grid(row=0, column=4, rowspan=4, padx=20, pady=0, sticky="nsew")

        btn_config = {"width": 10, "font": ("Times New Roman", 12, "bold")}
        tk.Button(frame_buttons, text="Thêm", bg="#2B7EF3", fg="white", command=self.them_nhan_vien_db, **btn_config).grid(row=0, column=0, pady=3)
        tk.Button(frame_buttons, text="Sửa", bg="#2B7EF3", fg="white", command=self.sua_nhan_vien_db, **btn_config).grid(row=1, column=0, pady=3)
        tk.Button(frame_buttons, text="Xóa", bg="#2B7EF3", fg="white", command=self.xoa_nhan_vien_db, **btn_config).grid(row=2, column=0, pady=3)
        tk.Button(frame_buttons, text="Làm mới", bg="#2B7EF3", fg="white", command=self.lam_moi_form_nv, **btn_config).grid(row=3, column=0, pady=3)

        # Bảng hiển thị danh sách nhân viên
        columns_nv = ("manv", "hoten", "sdt", "email", "tendangnhap", "matkhau", "vaitro")
        headers_text = ["Mã NV", "Họ Tên", "Số Điện Thoại", "Email", "Tên Đăng Nhập", "Mật Khẩu", "Vai Trò"]

        frame_table = tk.Frame(frame, bg="#7DA6CE")
        frame_table.place(relx=0.5, rely=0.74, anchor='center', width=1200, height=280)

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Times New Roman', 12, 'bold'))
        style.configure("Treeview", font=('Times New Roman', 12), rowheight=25)

        tree_scroll_y = tk.Scrollbar(frame_table, orient="vertical")
        tree_scroll_y.pack(side="right", fill="y")

        self.tree_nv = BangDuLieu(frame_table, columns=columns_nv, yscrollcommand=tree_scroll_y.set, show="headings")
        tree_scroll_y.config(command=self.tree_nv.yview)

        for col, heading in zip(columns_nv, headers_text):
            self.tree_nv.heading(col, text=heading, anchor="center")
            self.tree_nv.column(col, width=160, anchor="center")

        self.tree_nv.pack(fill="both", expand=True)

        self.load_data_nhan_vien()
        self.tree_nv.bind("<<TreeviewSelect>>", self.chon_dong_nhan_vien)

    def load_data_nhan_vien(self):
        try:
            conn = get_connection()
            if not conn:
                return
            cursor = conn.cursor()
            cursor.execute("SELECT manv, hoten, sodienthoai, email, tendangnhap, matkhau, vaitro FROM nhanvien")
            rows = cursor.fetchall()
            
            for item in self.tree_nv.get_children():
                self.tree_nv.delete(item)
                
            for row in rows:
                self.tree_nv.insert("", "end", values=row) # type: ignore
            conn.close()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải danh sách nhân viên:\n{e}")

    def chon_dong_nhan_vien(self, event):
        selected = self.tree_nv.selection()
        if not selected:
            return
        values = self.tree_nv.item(selected, "values") # type: ignore
        keys = ["Mã NV:", "Họ tên:", "SĐT:", "Email:", "Tên đăng nhập:", "Mật khẩu:", "Vai trò:"]
        for k, v in zip(keys, values):
            if k in self.entries_nv:
                widget = self.entries_nv[k]
                if isinstance(widget, ttk.Combobox):
                    widget.set(v)
                else:
                    widget.delete(0, tk.END)
                    widget.insert(0, v)

    def lam_moi_form_nv(self):
        for k, widget in self.entries_nv.items():
            if isinstance(widget, ttk.Combobox):
                widget.set("nhanvien")
            else:
                widget.delete(0, tk.END)

    def lay_vaitro_dang_nhap(self):
        """Hàm phụ trợ xác định vai trò của tài khoản đang đăng nhập"""
        if self.nhanvien and len(self.nhanvien) > 2:
            return self.nhanvien[2].strip().lower()
        if self.quyen == "admin":
            return "admin"
        return "nhanvien"

    def them_nhan_vien_db(self):
        data = [self.entries_nv[k].get().strip() for k in ["Mã NV:", "Họ tên:", "SĐT:", "Email:", "Tên đăng nhập:", "Mật khẩu:", "Vai trò:"]]
        if any(v == "" for v in data):
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập đầy đủ thông tin nhân viên!")
            return

        target_vaitro = data[6].lower()
        # Chặn tuyệt đối không cho tạo tài khoản mới mang quyền admin
        if target_vaitro == "admin":
            messagebox.showwarning("Không hợp lệ", "Vai trò Admin là duy nhất cho tài khoản hệ thống (admin/123), không được phép cấp quyền này!")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor() # type: ignore
            cursor.execute("""INSERT INTO nhanvien (manv, hoten, sodienthoai, email, tendangnhap, matkhau, vaitro)
                              VALUES (%s, %s, %s, %s, %s, %s, %s)""", tuple(data))
            conn.commit() # type: ignore
            conn.close() # type: ignore
            messagebox.showinfo("Thành công", "Đã thêm nhân viên mới!")
            self.load_data_nhan_vien()
            self.lam_moi_form_nv()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể thêm nhân viên (Trùng mã hoặc tên đăng nhập):\n{e}")

    def sua_nhan_vien_db(self):
        selected = self.tree_nv.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn nhân viên cần sửa trên bảng!")
            return

        target_vaitro_new = self.entries_nv["Vai trò:"].get().strip().lower()
        # Chặn tuyệt đối không cho đổi bất kỳ ai thành quyền admin
        if target_vaitro_new == "admin":
            messagebox.showwarning("Không hợp lệ", "Không được phép gán vai trò admin cho nhân viên!")
            return

        vals = (
            self.entries_nv["Họ tên:"].get().strip(),
            self.entries_nv["SĐT:"].get().strip(),
            self.entries_nv["Email:"].get().strip(),
            self.entries_nv["Tên đăng nhập:"].get().strip(),
            self.entries_nv["Mật khẩu:"].get().strip(),
            self.entries_nv["Vai trò:"].get().strip(),
            self.entries_nv["Mã NV:"].get().strip()
        )

        try:
            conn = get_connection()
            cursor = conn.cursor() # type: ignore
            cursor.execute("""UPDATE nhanvien SET hoten=%s, sodienthoai=%s, email=%s, 
                              tendangnhap=%s, matkhau=%s, vaitro=%s WHERE manv=%s""", vals)
            conn.commit() # type: ignore
            conn.close() # type: ignore
            messagebox.showinfo("Thành công", "Đã cập nhật thông tin nhân viên!")
            self.load_data_nhan_vien()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể cập nhật nhân viên:\n{e}")
    def xoa_nhan_vien_db(self):
        selected = self.tree_nv.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn nhân viên cần xóa trên bảng!")
            return

        values_target = self.tree_nv.item(selected[0], "values")
        manv = values_target[0]
        target_vaitro = values_target[6].strip().lower()

        vaitro_hien_tai = self.lay_vaitro_dang_nhap()

        # Kiểm tra phân quyền: Quản lý không được xóa tài khoản Admin
        if vaitro_hien_tai == "quanly" and target_vaitro == "admin":
            messagebox.showwarning("Không có quyền", "Tài khoản Quản lý không được phép xóa tài khoản Admin!")
            return

        if messagebox.askyesno("Xác nhận", f"Bạn có chắc chắn muốn xóa nhân viên mã {manv} không?"):
            try:
                conn = get_connection()
                cursor = conn.cursor() # type: ignore
                cursor.execute("DELETE FROM nhanvien WHERE manv = %s", (manv,))
                conn.commit() # type: ignore
                conn.close() # type: ignore
                messagebox.showinfo("Thành công", "Đã xóa nhân viên!")
                self.load_data_nhan_vien()
                self.lam_moi_form_nv()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể xóa nhân viên (Có thể đang vướng dữ liệu hóa đơn):\n{e}")