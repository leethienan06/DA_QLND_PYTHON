import datetime
import tkinter as tk
from tkinter import ttk, messagebox

import mysql.connector
from tkcalendar import DateEntry

from DatabaseQLND import get_connection
from tien_ich_giao_dien import gan_tien_ich, dinh_dang_vnd, doc_so_vnd, BangDuLieu


class BanHangKhachHangMixin:

    def giao_dien_ban_hang(self, frame):
        lbl_title = tk.Label(frame, text="QUẢN LÝ BÁN HÀNG", font=("Times New Roman", 28, "bold"), bg="#BEF0FF")
        lbl_title.pack(pady=15)

        frame_main = tk.Frame(frame, bg="#BEF0FF")
        frame_main.pack(fill="both", expand=True, padx=20, pady=10)
        frame_main.columnconfigure(0, weight=1)
        frame_main.columnconfigure(1, weight=1)

        frame_left = tk.Frame(frame_main, bg="#BEF0FF")
        frame_left.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        tk.Label(frame_left, text="🔍 Tìm kiếm sản phẩm", font=("Times New Roman", 14),
                 bg="#BEF0FF").pack(anchor="w", pady=5)

        search_box = tk.Frame(frame_left, bg="#BEF0FF")
        search_box.pack(anchor="w", pady=5)

        self.entry_search = tk.Entry(search_box, width=25, font=("Times New Roman", 13))
        self.entry_search.pack(side="left", ipady=3)

        tk.Button(search_box, text="Tìm", font=("Times New Roman", 12, "bold"), bg="#5DADE2", fg="white",
                  width=6, command=self.tim_kiem_san_pham).pack(side="left", padx=8)

        columns = ("stt", "ma", "ten", "loai", "dvt", "ton", "gia")
        self.tree_sp = BangDuLieu(frame_left, columns=columns, show="headings", height=18)

        for col, name in zip(columns, ["STT", "Mã SP", "Tên Thuốc", "Loại", "Đơn vị tính", "Tồn kho", "Đơn giá"]):
            self.tree_sp.heading(col, text=name, anchor="center")
            self.tree_sp.column(col, width=110, anchor="center")

        self.tree_sp.pack(fill="both", expand=True)
        self.tree_sp.bind("<Double-1>", self.chon_san_pham)

        tk.Frame(frame_main, width=2, bg="black").grid(row=0, column=0, sticky="e")

        frame_right = tk.Frame(frame_main, bg="#BEF0FF")
        frame_right.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        info_frame = tk.Frame(frame_right, bg="#BEF0FF")
        info_frame.pack(anchor="w")

        tk.Label(info_frame, text="Nhân viên", font=("Times New Roman", 14), bg="#BEF0FF").grid(
            row=0, column=0, padx=5, pady=8)
        self.cb_nv = ttk.Combobox(info_frame, width=24, font=("Times New Roman", 12))######
        self.cb_nv.grid(row=0, column=1)
        self.load_nhan_vien()

        tk.Label(info_frame, text="Khách hàng", font=("Times New Roman", 14), bg="#BEF0FF").grid(
            row=1, column=2, padx=5, pady=8)
        self.cb_kh = ttk.Combobox(info_frame, width=24, font=("Times New Roman", 12))######
        self.cb_kh.grid(row=1, column=3)
        self.load_khach_hang()

        tk.Label(info_frame, text="Ngày", font=("Times New Roman", 14), bg="#BEF0FF").grid(
            row=0, column=2, padx=10)
        self.date = DateEntry(info_frame, width=15, date_pattern="dd/mm/yyyy", font=("Times New Roman", 12))
        self.date.grid(row=0, column=3)

        tk.Label(info_frame, text="Mã HĐ", font=("Times New Roman", 14), bg="#BEF0FF").grid(
            row=1, column=0, padx=5, pady=8)
        self.entry_mahd = tk.Entry(info_frame, width=22, font=("Times New Roman", 12))
        self.entry_mahd.grid(row=1, column=1)
        self.entry_mahd.insert(0, "HD0")

        tk.Label(frame_right, text="Sản phẩm đã chọn", font=("Times New Roman", 18, "bold"),
                 bg="#BEF0FF").pack(pady=10)
        frame_chon = tk.Frame(frame_right, bg="#BEF0FF")
        frame_chon.pack(fill="x")

        columns2 = ("ten", "sl", "gia", "thanhtien")
        self.tree_chon = BangDuLieu(frame_chon, columns=columns2, show="headings", height=7)

        total_frame = tk.Frame(frame_right, bg="#BEF0FF")
        total_frame.pack(fill="x", pady=10)

        tk.Label(total_frame, text="Tổng tiền:", bg="#BEF0FF",
                 font=("Times New Roman", 16, "bold")).pack(side="left", padx=5)

        self.lbl_tong_tien = tk.Label(total_frame, text=dinh_dang_vnd(0), bg="#BEF0FF",
                                      font=("Times New Roman", 16, "bold"), fg="red")
        self.lbl_tong_tien.pack(side="right", padx=5)

        for col, name in zip(columns2, ["Tên sản phẩm", "SL", "Đơn giá", "Thành tiền"]):
            self.tree_chon.heading(col, text=name, anchor="center")
            self.tree_chon.column(col, width=130, anchor="center")

        self.tree_chon.pack(fill="both")
        self.tree_sp.bind("<<TreeviewSelect>>", self.chon_san_pham)

        self.frame_soluong = tk.Frame(frame_right, bg="#BEF0FF")
        self.frame_soluong.pack(pady=10, fill="x")

        frame_btn = tk.Frame(frame_right, bg="#BEF0FF")
        frame_btn.pack(pady=25)

        tk.Button(frame_btn, text="Hủy", width=12, bg="#ff4d4d", fg="white", font=("Times New Roman", 14),
                  command=self.huy_gio_hang).pack(side="left", padx=15)
        tk.Button(frame_btn, text="Thanh Toán", width=15, bg="#2B7EF3", fg="white",
                  font=("Times New Roman", 14), command=self.mo_hoa_don).pack(side="left", padx=15)

        self.load_san_pham()

    def load_san_pham(self):
        try:
            conn = get_connection()
            cursor = conn.cursor() # type: ignore

            query = """SELECT t.mathuoc, t.tenthuoc, l.tenloai, t.donvitinh, t.soluongton, t.dongiaban
                       FROM thuoc t INNER JOIN loaithuoc l ON t.maloai = l.maloai ORDER BY t.mathuoc"""
            cursor.execute(query)
            rows = cursor.fetchall()

            for item in self.tree_sp.get_children():
                self.tree_sp.delete(item)

            stt = 1
            for r in rows:
                self.tree_sp.insert("", "end", values=(stt, r[0], r[1], r[2], r[3], r[4], dinh_dang_vnd(r[5]))) # type: ignore
                stt += 1

            conn.close() # type: ignore

        except Exception as e:
            messagebox.showerror("Lỗi load sản phẩm", str(e))

    def load_khach_hang(self):
        try:
            conn = get_connection()
            cur = conn.cursor() # type: ignore

            cur.execute("SELECT makh, hoten FROM khachhang ORDER BY hoten")
            rows = cur.fetchall()

            ds = [f"{r[0]} - {r[1]}" for r in rows] # type: ignore
            self.cb_kh["values"] = ds

            if ds:
                self.cb_kh.set(ds[0])

            conn.close() # type: ignore

        except Exception as e:
            print("Lỗi load khách hàng:", e)

    def tim_kiem_san_pham(self):
        keyword = self.entry_search.get().strip()

        try:
            conn = get_connection()
            cursor = conn.cursor() # type: ignore

            sql = """SELECT t.mathuoc, t.tenthuoc, l.tenloai, t.donvitinh, t.soluongton, t.dongiaban
                     FROM THUOC t JOIN LOAITHUOC l ON t.maloai = l.maloai
                     WHERE t.tenthuoc LIKE %s OR t.mathuoc LIKE %s"""
            cursor.execute(sql, (f"%{keyword}%", f"%{keyword}%"))
            results = cursor.fetchall()
            conn.close() # type: ignore

            for item in self.tree_sp.get_children():
                self.tree_sp.delete(item)

            stt = 1
            for row in results:
                self.tree_sp.insert("", "end",
                                    values=(stt, row[0], row[1], row[2], row[3], row[4], dinh_dang_vnd(row[5]))) # type: ignore
                stt += 1

        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi MySQL", f"{err}")

    def load_nhan_vien(self):
        try:
            conn = get_connection()
            cur = conn.cursor() # type: ignore

            cur.execute("SELECT manv, hoten FROM nhanvien ORDER BY hoten")
            rows = cur.fetchall()

            danh_sach = [f"{r[0]} - {r[1]}" for r in rows] # type: ignore
            self.cb_nv["values"] = danh_sach

            if danh_sach:
                self.cb_nv.set(danh_sach[0])

            conn.close() # type: ignore

        except Exception as e:
            print("Lỗi load nhân viên:", e)

    def chon_san_pham(self, event=None):
        selected = self.tree_sp.focus()
        if not selected:
            return

        values = self.tree_sp.item(selected, "values")

        ten = values[2]
        gia = doc_so_vnd(values[6])

        for item in self.tree_chon.get_children():
            row = self.tree_chon.item(item, "values")
            if row[0] == ten:
                sl = int(row[1]) + 1
                thanhtien = sl * gia
                self.tree_chon.item(item, values=(ten, sl, dinh_dang_vnd(gia), dinh_dang_vnd(thanhtien)))
                self.cap_nhat_tong_tien()
                return

        self.tree_chon.insert("", "end", values=(ten, 1, dinh_dang_vnd(gia), dinh_dang_vnd(gia)))
        self.cap_nhat_tong_tien()

    def cap_nhat_tong_tien(self):
        tong = 0
        for item in self.tree_chon.get_children():
            values = self.tree_chon.item(item, "values")
            tong += doc_so_vnd(values[3])

        self.lbl_tong_tien.config(text=dinh_dang_vnd(tong))

    def huy_gio_hang(self):
        for item in self.tree_chon.get_children():
            self.tree_chon.delete(item)
        self.cap_nhat_tong_tien()

    def mo_hoa_don(self):
        ten_nv = self.cb_nv.get()
        ma_hd = self.entry_mahd.get()

        makh = self.lay_ma_khach_hang()
        chuoi_kh = self.cb_kh.get()
        ten_kh = chuoi_kh.split(" - ", 1)[1] if " - " in chuoi_kh else chuoi_kh

        ngay = datetime.datetime.now().strftime("%d/%m/%Y")

        danh_sach = []
        tong_tien = 0

        for item in self.tree_chon.get_children():
            ten, sl, gia, thanhtien = self.tree_chon.item(item, "values")
            tt_num = doc_so_vnd(thanhtien)
            tong_tien += tt_num
            danh_sach.append((ten, sl, gia, thanhtien))

        self.tongtien_hd = tong_tien

        self.hien_hoa_don(ma_hd, ten_nv, ten_kh, makh, ngay, danh_sach, tong_tien)

    def hien_hoa_don(self, ma_hd, ten_nv, ten_kh, makh, ngay, danh_sach, tong_tien):
        win = tk.Toplevel(self.root) # type: ignore
        win.title("Hóa Đơn Bán Hàng")
        win.geometry("540x665")
        win.config(bg="white")
        gan_tien_ich(win)

        frame_top = tk.Frame(win, bg="white")
        frame_top.pack(fill="x", pady=10, padx=15)

        tk.Label(frame_top, text="Mã hóa đơn:", font=("Times New Roman", 12, "bold"), bg="white").grid(
            row=0, column=0, sticky="w", pady=3)
        self.label_mahd = tk.Label(frame_top, text=ma_hd, font=("Times New Roman", 12), bg="white")
        self.label_mahd.grid(row=0, column=1, sticky="w", pady=3)

        tk.Label(frame_top, text="Tên nhân viên:", font=("Times New Roman", 12, "bold"), bg="white").grid(
            row=1, column=0, sticky="w", pady=3)
        self.label_tennv = tk.Label(frame_top, text=ten_nv, font=("Times New Roman", 12), bg="white")
        self.label_tennv.grid(row=1, column=1, sticky="w", pady=3)

        tk.Label(frame_top, text="Ngày:", font=("Times New Roman", 12, "bold"), bg="white").grid(
            row=2, column=0, sticky="w", pady=3)
        self.label_ngay = tk.Label(frame_top, text=ngay, font=("Times New Roman", 12), bg="white")
        self.label_ngay.grid(row=2, column=1, sticky="w", pady=3)

        tk.Label(frame_top, text="Khách hàng:", font=("Times New Roman", 12, "bold"), bg="white").grid(
            row=3, column=0, sticky="w", pady=3)
        self.label_tenkh = tk.Label(frame_top, text=ten_kh, font=("Times New Roman", 12), bg="white")
        self.label_tenkh.grid(row=3, column=1, sticky="w", pady=3)

        tk.Label(win, text="Chi tiết sản phẩm", font=("Times New Roman", 14, "bold"),
                 bg="white").pack(anchor="w", padx=15, pady=(10, 0))

        frame_table = tk.Frame(win, bg="white")
        frame_table.pack(padx=15, pady=5, fill="x")

        # Các cột chia theo tỉ lệ; mọi ô (tiêu đề + dữ liệu) đều căn giữa trong cột
        for col, trong_so in enumerate([4, 1, 3, 3]):
            frame_table.columnconfigure(col, weight=trong_so, uniform="cot_hd")

        for col, txt in enumerate(["Tên Sản Phẩm", "SL", "Đơn giá", "Thành Tiền"]):
            tk.Label(frame_table, text=txt, font=("Times New Roman", 12, "bold"),
                     bg="white", anchor="center").grid(row=0, column=col, sticky="ew")

        for i, (ten, sl, gia, tt) in enumerate(danh_sach, start=1):
            tk.Label(frame_table, text=ten, font=("Times New Roman", 12), bg="white",
                     anchor="center", justify="center", wraplength=160).grid(row=i, column=0, sticky="ew")
            tk.Label(frame_table, text=sl, font=("Times New Roman", 12), bg="white",
                     anchor="center").grid(row=i, column=1, sticky="ew")
            tk.Label(frame_table, text=gia, font=("Times New Roman", 12), bg="white",
                     anchor="center").grid(row=i, column=2, sticky="ew")
            tk.Label(frame_table, text=tt, font=("Times New Roman", 12), bg="white",
                     anchor="center").grid(row=i, column=3, sticky="ew")

        tk.Frame(win, height=2, bg="black").pack(fill="x", padx=15, pady=10)

        frame_tong = tk.Frame(win, bg="white")
        frame_tong.pack(fill="x", padx=15)

        tk.Label(frame_tong, text="Khách thanh toán", font=("Times New Roman", 13), bg="white").pack(side="left")
        tk.Label(frame_tong, text=dinh_dang_vnd(tong_tien), font=("Times New Roman", 13, "bold"),
                 bg="white", fg="black").pack(side="right")

        frame_btn = tk.Frame(win, bg="white")
        frame_btn.pack(pady=25)

        tk.Button(frame_btn, text="Đóng", width=12, font=("Times New Roman", 14), bg="#BFBFBF", fg="black",
                  command=win.destroy).pack(side="left", padx=20)
        tk.Button(frame_btn, text="Lưu", width=12, font=("Times New Roman", 14), bg="#00C2F3", fg="white",
                  command=self.luu_hoa_don).pack(side="left", padx=20)

    def lay_ma_nhan_vien(self, ten_nv):
        try:
            conn = get_connection()
            cur = conn.cursor() # type: ignore

            sql = "SELECT manv FROM nhanvien WHERE TRIM(LOWER(hoten)) = TRIM(LOWER(%s))"
            cur.execute(sql, (ten_nv,))

            result = cur.fetchone()
            conn.close() # type: ignore
            return result[0] if result else None # type: ignore
        except Exception as e:
            print("Lỗi SQL:", e)
            return None

    def lay_ma_khach_hang(self):
        try:
            txt = self.cb_kh.get()
            if " - " in txt:
                return txt.split(" - ")[0]
            return None
        except Exception:
            return None

    def luu_hoa_don(self):
        try:
            ngay_raw = self.label_ngay.cget("text")
            tongtien = self.tongtien_hd

            raw_nv = self.cb_nv.get()
            if " - " not in raw_nv:
                messagebox.showerror("Lỗi", "Nhân viên không hợp lệ!")
                return
            manv = raw_nv.split(" - ")[0]

            raw_kh = self.cb_kh.get()
            if " - " not in raw_kh:
                messagebox.showerror("Lỗi", "Khách hàng không hợp lệ!")
                return
            makh = raw_kh.split(" - ")[0]

            ngay = datetime.datetime.strptime(ngay_raw, "%d/%m/%Y").strftime("%Y-%m-%d")

            conn = get_connection()
            cur = conn.cursor() # type: ignore

            def tao_ma_hoa_don(cur):
                cur.execute("SELECT MAX(CAST(SUBSTRING(mahd, 3) AS UNSIGNED)) FROM HOADON")
                so_lon_nhat = cur.fetchone()[0] or 0
                return f"HD{so_lon_nhat + 1:03d}"

            ma_hd = tao_ma_hoa_don(cur)
            sql_hd = "INSERT INTO HOADON (mahd, manv, makh, ngaylap, tongtien) VALUES (%s, %s, %s, %s, %s)"
            cur.execute(sql_hd, (ma_hd, manv, makh, ngay, tongtien))

            sql_ct = """INSERT INTO CHITIETHD (mahd, mathuoc, soluong, dongia, thanhtien)
                        VALUES (%s, %s, %s, %s, %s)"""

            for item in self.tree_chon.get_children():
                ten_sp, sl, gia, thanh_tien = self.tree_chon.item(item, "values")
                sl = int(sl)
                gia = doc_so_vnd(gia)
                thanh_tien = doc_so_vnd(thanh_tien)

                cur.execute("SELECT mathuoc, soluongton FROM THUOC WHERE tenthuoc=%s", (ten_sp,))
                result = cur.fetchone()
                if not result:
                    messagebox.showerror("Lỗi", f"Không tìm thấy sản phẩm: {ten_sp}")
                    conn.rollback() # type: ignore
                    conn.close() # type: ignore
                    return

                ma_thuoc, ton_kho = result

                if ton_kho < sl: # type: ignore
                    messagebox.showerror(
                        "Lỗi", f"Sản phẩm '{ten_sp}' chỉ còn {ton_kho} trong kho — không đủ để bán {sl}!")
                    conn.rollback() # type: ignore
                    conn.close() # type: ignore
                    return

                cur.execute(sql_ct, (ma_hd, ma_thuoc, sl, gia, thanh_tien)) # type: ignore

                cur.execute("UPDATE THUOC SET soluongton = soluongton - %s WHERE mathuoc = %s", (sl, ma_thuoc)) # type: ignore

            conn.commit() # type: ignore
            conn.close() # type: ignore

            self.load_san_pham()

            try:
                self.tree.delete(*self.tree.get_children()) # type: ignore
                self.load_data() # type: ignore
            except Exception as e:
                print("Không thể cập nhật bảng Thuốc:", e)

            for item in self.tree_chon.get_children():
                self.tree_chon.delete(item)
            self.lbl_tong_tien.config(text=dinh_dang_vnd(0))

            messagebox.showinfo("Thành công", "Lưu hóa đơn thành công!")
            try:
                self.tinh_bao_cao() # type: ignore
            except Exception:
                pass

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu hóa đơn!\n{e}")

    def get_makh(self):
        raw = self.cb_kh.get()
        if " - " in raw:
            return raw.split(" - ")[0].strip()
        return None

    def giao_dien_khach_hang(self, frame):
        lbl_title = tk.Label(frame, text="QUẢN LÝ KHÁCH HÀNG", font=("Times New Roman", 28, "bold"),
                             bg="#BEF0FF", fg="black")
        lbl_title.pack(pady=15)

        frame_form = tk.Frame(frame, bg="#BEF0FF", bd=2, relief="ridge")
        frame_form.place(relx=0.5, rely=0.25, anchor="center", width=800, height=200)

        tk.Label(frame_form, text="Nhập thông tin", font=("Times New Roman", 16, "bold"),
                 bg="#BEF0FF", fg="black").grid(row=0, column=0, sticky="w", padx=10, pady=(8, 2))

        tk.Label(frame_form, text="Mã khách hàng:", font=("Times New Roman", 13, "bold"),
                 bg="#BEF0FF").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.entry_makh = tk.Entry(frame_form, font=("Times New Roman", 13), width=20)
        self.entry_makh.grid(row=1, column=1, pady=5)

        tk.Label(frame_form, text="Tên khách hàng:", font=("Times New Roman", 13, "bold"),
                 bg="#BEF0FF").grid(row=1, column=2, padx=10, pady=5, sticky="e")
        self.entry_tenkh = tk.Entry(frame_form, font=("Times New Roman", 13), width=30)
        self.entry_tenkh.grid(row=1, column=3, pady=5)

        tk.Label(frame_form, text="Số điện thoại:", font=("Times New Roman", 13, "bold"),
                 bg="#BEF0FF").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.entry_sdt = tk.Entry(frame_form, font=("Times New Roman", 13), width=20)
        self.entry_sdt.grid(row=2, column=1, pady=5)

        tk.Label(frame_form, text="Địa chỉ:", font=("Times New Roman", 13, "bold"),
                 bg="#BEF0FF").grid(row=2, column=2, padx=10, pady=5, sticky="e")
        self.entry_diachi = tk.Entry(frame_form, font=("Times New Roman", 13), width=30)
        self.entry_diachi.grid(row=2, column=3, pady=5)

        frame_btn = tk.Frame(frame_form, bg="#BEF0FF")
        frame_btn.grid(row=4, column=0, columnspan=4, pady=(20, 5))

        btn_style = {"font": ("Times New Roman", 13, "bold"), "width": 10, "height": 1, "bd": 0}

        tk.Button(frame_btn, text="Thêm", bg="#2B7EF3", fg="white", command=self.them_khach_hang,
                  **btn_style).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Sửa", bg="#2B7EF3", fg="white", command=self.sua_khach_hang,
                  **btn_style).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Xóa", bg="#2B7EF3", fg="white", command=self.xoa_khach_hang,
                  **btn_style).pack(side="left", padx=10)
        tk.Button(frame_btn, text="Lưu", bg="#2B7EF3", fg="white", command=self.luu_khach_hang,
                  **btn_style).pack(side="left", padx=10)

        frame_table = tk.Frame(frame, bg="#BEF0FF")
        frame_table.place(relx=0.5, rely=0.7, anchor="center", width=900, height=350)

        columns = ("makh", "tenkh", "sdt", "diachi")
        self.tree_kh = BangDuLieu(frame_table, columns=columns, show="headings", height=8)

        self.tree_kh.heading("makh", text="Mã Khách Hàng", anchor="center")
        self.tree_kh.heading("tenkh", text="Tên Khách Hàng", anchor="center")
        self.tree_kh.heading("sdt", text="Số Điện Thoại", anchor="center")
        self.tree_kh.heading("diachi", text="Địa Chỉ", anchor="center")

        for col, w in zip(columns, [180, 240, 180, 240]):
            self.tree_kh.column(col, width=w, anchor="center")

        self.tree_kh.pack(fill="both", expand=True, padx=10, pady=5)
        self.tree_kh.bind("<<TreeviewSelect>>", self.chon_khach_hang)

        self.load_khach_hang_QLKH()

    def load_khach_hang_QLKH(self):
        try:
            if not hasattr(self, "tree_kh"):
                print(">>> WARNING: Treeview chưa sẵn sàng, bỏ qua load_khach_hang()")
                return
            conn = get_connection()
            cur = conn.cursor() # type: ignore

            cur.execute("SELECT makh, hoten, sodienthoai, diachi FROM khachhang ORDER BY makh")
            rows = cur.fetchall()

            for item in self.tree_kh.get_children():
                self.tree_kh.delete(item)

            for r in rows:
                self.tree_kh.insert("", "end", values=r) # pyright: ignore[reportArgumentType]

            assert conn is not None
            conn.close()

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải dữ liệu khách hàng!\n{e}")

    def chon_khach_hang(self, event):
        selected_item = self.tree_kh.focus()
        if not selected_item:
            return

        values = self.tree_kh.item(selected_item, "values")
        if len(values) < 4:
            return

        for entry, val in zip((self.entry_makh, self.entry_tenkh, self.entry_sdt, self.entry_diachi), values):
            entry.delete(0, tk.END)
            entry.insert(0, val)

    def them_khach_hang(self):
        makh = self.entry_makh.get().strip()
        tenkh = self.entry_tenkh.get().strip()
        sdt = self.entry_sdt.get().strip()
        diachi = self.entry_diachi.get().strip()

        if not makh or not tenkh:
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập Mã KH và Tên KH!")
            return

        for child in self.tree_kh.get_children():
            values = self.tree_kh.item(child, "values")
            if makh.lower() == values[0].lower():
                messagebox.showwarning("Trùng dữ liệu", f"Mã khách hàng '{makh}' đã tồn tại!")
                return
            if tenkh.lower() == values[1].lower():
                messagebox.showwarning("Trùng dữ liệu", f"Tên khách hàng '{tenkh}' đã tồn tại!")
                return

        self.tree_kh.insert("", "end", values=(makh, tenkh, sdt, diachi))
        messagebox.showinfo("Thành công", "Đã thêm khách hàng.")

    def sua_khach_hang(self):
        selected = self.tree_kh.focus()
        if not selected:
            messagebox.showwarning("Chọn dòng", "Vui lòng chọn 1 khách hàng để sửa.")
            return

        makh = self.entry_makh.get().strip()
        tenkh = self.entry_tenkh.get().strip()
        sdt = self.entry_sdt.get().strip()
        diachi = self.entry_diachi.get().strip()

        self.tree_kh.item(selected, values=(makh, tenkh, sdt, diachi))
        messagebox.showinfo("Thành công", "Đã sửa khách hàng.")

    def xoa_khach_hang(self):
        selected = self.tree_kh.focus()
        if not selected:
            messagebox.showwarning("Chọn dòng", "Vui lòng chọn 1 khách hàng để xóa.")
            return

        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa khách hàng này?"):
            self.tree_kh.delete(selected)
            messagebox.showinfo("Thành công", "Đã xóa khách hàng.")

    def luu_khach_hang(self):
        try:
            makh = self.entry_makh.get().strip()
            ten = self.entry_tenkh.get().strip()
            sdt = self.entry_sdt.get().strip()
            diachi = self.entry_diachi.get().strip()

            if not makh or not ten:
                messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập đủ mã và tên khách hàng!")
                return

            conn = get_connection()
            cur = conn.cursor() # type: ignore

            cur.execute("SELECT COUNT(*) FROM khachhang WHERE makh=%s", (makh,))
            exists = cur.fetchone()[0] > 0 # type: ignore

            if exists:
                sql = "UPDATE khachhang SET hoten=%s, sodienthoai=%s, diachi=%s WHERE makh=%s"
                cur.execute(sql, (ten, sdt, diachi, makh))
            else:
                sql = "INSERT INTO khachhang (makh, hoten, sodienthoai, diachi) VALUES (%s, %s, %s, %s)"
                cur.execute(sql, (makh, ten, sdt, diachi))

            conn.commit() # type: ignore
            conn.close() # type: ignore

            self.load_khach_hang_QLKH()
            messagebox.showinfo("Thành công", "Lưu khách hàng thành công!")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu khách hàng!\n{e}")
