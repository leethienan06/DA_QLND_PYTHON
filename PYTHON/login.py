import tkinter
from tkinter import * # type: ignore
from tkinter import messagebox
from PIL import Image, ImageTk
from DatabaseQLND import get_connection
from quanly_thuoc import QuanLyThuoc
from tien_ich_giao_dien import gan_tien_ich


class Login:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản lý cửa hàng mua bán thuốc nông dược ")
        root.config(bg="#2B7EF3")

        self.window_width = 380
        self.window_height = 345

        gan_tien_ich(root, bg="#FDFEFF")

        self.username = StringVar()
        self.password = StringVar()

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width // 2) - (self.window_width // 2)
        y = (screen_height // 2) - (self.window_height // 2)
        root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

        self.logo_image = Image.open(r"D:\PYTHON_DOAN\LOGO CỬA HÀNG VẬT TƯ CỦA ÂN.png")
        self.logo_image = self.logo_image.resize((90, 90))
        self.logo_photo = ImageTk.PhotoImage(self.logo_image)
        self.logo_label = Label(root, image=self.logo_photo, bg='#2B7EF3')
        self.logo_label.place(x=145, y=20)

        Label(root, text="Tên đăng nhập: ", font=('times new roman', 13, 'bold'), bg="#2B7EF3").place(x=30, y=120)
        self.entry_username = Entry(root, textvariable=self.username, font=('Times New Roman', 14))
        self.entry_username.place(x=150, y=120)

        Label(root, text="Mật khẩu: ", font=('times new roman', 13, 'bold'), bg="#2B7EF3").place(x=65, y=160)
        self.entry_password = Entry(root, textvariable=self.password, show='*', font=('Times New Roman', 14))
        self.entry_password.place(x=150, y=160)

        Button(root, text="Đăng nhập", command=self.login, font=('Times New Roman', 13), bg="#BEF0FF", width=10).place(x=70, y=230)
        Button(root, text="Đăng ký", command=self.mo_form_dang_ky, font=('Times New Roman', 13), bg="#BEF0FF", width=10).place(x=210, y=230)
        self.entry_username.focus_set()

    def login(self):
        user = self.username.get().strip()
        pw = self.password.get().strip()

        if user == "" or pw == "":
            messagebox.showerror("Lỗi", "Vui lòng nhập tên đăng nhập và mật khẩu")
            return

        if user == "admin" and pw == "123":
            messagebox.showinfo("Thành công", "Đăng nhập thành công với quyền Admin!")
            self.root.destroy()
            QuanLyThuoc(Tk(), quyen="admin", nhanvien=("ADMIN", "Quản trị viên", "admin"))
            return

        try:
            conn = get_connection()
            cur = conn.cursor() # type: ignore
            sql = "SELECT manv, hoten, vaitro FROM nhanvien WHERE tendangnhap=%s AND matkhau=%s"
            cur.execute(sql, (user, pw))
            nv = cur.fetchone()
            conn.close() # type: ignore

            if nv:
                manv, hoten, vaitro = nv
                vaitro_chuan = vaitro.strip().lower() if vaitro else "nhanvien" # pyright: ignore[reportAttributeAccessIssue]
                
                # Nếu là admin hoặc quanly thì đều được cấp giao diện quản trị đầy đủ
                if vaitro_chuan in ["admin", "quanly"]:
                    quyen_han = "admin"
                else:
                    quyen_han = "nhanvien"

                messagebox.showinfo("Thành công", f"Xin chào {hoten}!")
                self.root.destroy()
                QuanLyThuoc(Tk(), quyen=quyen_han, nhanvien=nv)
            else:
                messagebox.showerror("Lỗi", "Tên đăng nhập hoặc mật khẩu không đúng")
                self.entry_username.delete(0, tkinter.END)
                self.entry_password.delete(0, tkinter.END)
                self.entry_username.focus_set()

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi kết nối cơ sở dữ liệu:\n{e}")
    def mo_form_dang_ky(self):
        self.root.withdraw()
        win = Toplevel(self.root)
        win.title("Đăng ký nhân viên")
        win.geometry("400x445")
        win.config(bg="#BEF0FF")
        gan_tien_ich(win)

        Label(win, text="ĐĂNG KÝ NHÂN VIÊN", font=('Times New Roman', 16, 'bold'), bg="#BEF0FF").pack(pady=10)

        labels = ["Mã NV:", "Họ tên:", "Số điện thoại:", "Email:", "Tên đăng nhập:", "Mật khẩu:"]
        entries = {}
        for i, txt in enumerate(labels):
            Label(win, text=txt, font=('Times New Roman', 12, 'bold'), bg="#BEF0FF").place(x=30, y=60 + i * 40)
            e = Entry(win, font=('Times New Roman', 12), width=25)
            e.place(x=160, y=60 + i * 40)
            entries[txt] = e

        def luu_nhan_vien():
            data = [entries[lbl].get().strip() for lbl in labels]
            if any(d == "" for d in data):
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
                return
            try:
                conn = get_connection()
                cur = conn.cursor() # type: ignore
                # Thêm mặc định vaitro là 'nhanvien' khi đăng ký tài khoản mới
                sql = """INSERT INTO nhanvien (manv, hoten, sodienthoai, email, tendangnhap, matkhau, vaitro)
                         VALUES (%s, %s, %s, %s, %s, %s, 'nhanvien')"""
                cur.execute(sql, tuple(data))
                conn.commit() # type: ignore
                conn.close() # type: ignore
                messagebox.showinfo("Thành công", "Đăng ký tài khoản thành công!")
                win.destroy()
                self.root.deiconify()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu nhân viên!\n{e}")

        Button(win, text="Đăng ký", command=luu_nhan_vien, font=('Times New Roman', 13),
               bg="#2B7EF3", fg="white", width=10).place(x=150, y=320)

        def on_close():
            win.destroy()
            self.root.deiconify()

        win.protocol("WM_DELETE_WINDOW", on_close)
