import os
import sys
import subprocess
import warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)
import tkinter as tk
from tkinter import Image, messagebox

MAIN_APP = "main_app.py"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, r"D:\PYTHON_DOAN\PYTHON")
from tien_ich_giao_dien import gan_tien_ich


def chay_chuong_trinh(ten_file=r"D:\PYTHON_DOAN\PYTHON\main.py", dong_cua_so_hien_tai=True):

    duong_dan = os.path.join(BASE_DIR, ten_file)
    if not os.path.exists(duong_dan):
        messagebox.showerror("Lỗi", f"Không tìm thấy file:\n{duong_dan}")
        return
    try:
        subprocess.Popen([sys.executable, duong_dan], cwd=BASE_DIR)
        if dong_cua_so_hien_tai:
            root.destroy()
    except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể chạy chương trình:\n{e}")


def thong_bao_chua_co():
    messagebox.showinfo("Thông báo", "Chức năng này sẽ mở sau khi bấm BEGIN.")


def gioi_thieu():
    messagebox.showinfo(
        "Giới thiệu",
        "Ứng dụng quản lý cửa hàng mua bán thuốc nông dược\n"
        "Python - Tkinter - SQLite3",
    )


root = tk.Tk()
root.title("Quản lý cửa hàng thuốc nông dược")
root.geometry("950x730")
root.configure(bg="#f0f0f0")

menubar = tk.Menu(root)

menu_ct = tk.Menu(menubar, tearoff=0)
menu_ct.add_command(label="Bắt đầu", command=chay_chuong_trinh)
menu_ct.add_separator()
menu_ct.add_command(label="Thoát", command=root.destroy)
menubar.add_cascade(label="Chương trình", menu=menu_ct)

menu_dm = tk.Menu(menubar, tearoff=0)
menu_dm.add_command(label="Danh mục", command=thong_bao_chua_co)
menubar.add_cascade(label="Danh mục", menu=menu_dm)

menu_nv = tk.Menu(menubar, tearoff=0)
menu_nv.add_command(label="Nghiệp vụ", command=thong_bao_chua_co)
menubar.add_cascade(label="Nghiệp vụ", menu=menu_nv)

menu_bc = tk.Menu(menubar, tearoff=0)
menu_bc.add_command(label="Báo cáo", command=thong_bao_chua_co)
menubar.add_cascade(label="Báo cáo", menu=menu_bc)

menu_gd = tk.Menu(menubar, tearoff=0)
menu_gd.add_command(label="Giới thiệu", command=gioi_thieu)
menubar.add_cascade(label="Giúp đỡ", menu=menu_gd)

root.config(menu=menubar)

gan_tien_ich(root, bg="#f0f0f0")

khung = tk.Frame(root, bg="#f0f0f0")
khung.pack(expand=True, fill="both")

tk.Label(
    khung,
    text="BÁO CÁO ĐỒ ÁN\nChuyên đề Python (COS525)",
    font=("Arial", 22, "bold"),
    bg="#f0f0f0",
    justify="center",
).pack(pady=(90, 25))

tk.Label(
    khung,
    text="Đề tài: XÂY DỰNG ỨNG DỤNG QUẢN LÝ CỬA HÀNG MUA BÁN\n"
         "THUỐC NÔNG DƯỢC VỚI PYTHON, TKINTER VÀ SQLITE3",
    font=("Arial", 22, "bold"),
    bg="#f0f0f0",
    justify="center",
).pack(pady=10)

tk.Label(
    khung,
    text="Giảng viên hướng dẫn\nThs. Nguyễn Ngọc Minh - Khoa CNTT - Trường ĐHAG",
    font=("Arial", 14),
    bg="#f0f0f0",
    justify="center",
).pack(pady=(35, 15))

tk.Label(
    khung,
    text="Sinh viên thực hiện :      Lê Thiên Ân - MSSV: DTH245706\n"
         "Sinh viên thực hiện :      Huỳnh Trọng Ân - MSSV: DTH245704",
    font=("Arial", 14),
    bg="#f0f0f0",
    justify="center",
).pack(pady=15)

tk.Label(
    khung,
    text="Cơ sở dữ liệu: QLND.db (SQLite3)",
    font=("Arial", 13, "italic"),
    bg="#f0f0f0",
).pack(pady=(30, 0))

tk.Button(
    khung,
    text="BEGIN",
    font=("Arial", 16, "bold"),
    bg="#2B7EF3",
    fg="white",
    activebackground="#BEF0FF",
    activeforeground="black",
    width=14,
    height=1,
    cursor="hand2",
    command=chay_chuong_trinh,
).pack(side="bottom", pady=45)

root.mainloop()