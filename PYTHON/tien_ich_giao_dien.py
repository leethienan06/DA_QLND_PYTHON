import datetime
import json
import os
import queue
import re
import threading
import time
import tkinter as tk
from tkinter import font as tkfont, ttk
import urllib.error
import urllib.parse
import urllib.request

TEN_DIA_DIEM = "Long Xuyên"
VI_DO, KINH_DO = 10.3711, 105.4328
THOI_GIAN_LAM_MOI_TT = 600
THOI_GIAN_THU_LAI_TT = 60

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"
HE_THONG_CHAT = (
    "Bạn là trợ lý của cửa hàng mua bán thuốc nông dược ở Long Xuyên, An Giang. "
    "Trả lời ngắn gọn, thân thiện bằng tiếng Việt. Hỗ trợ cách dùng phần mềm quản lý, "
    "kiến thức cơ bản về thuốc bảo vệ thực vật và an toàn khi sử dụng. "
    "Không đưa ra liều lượng cụ thể nếu không chắc; nhắc đọc nhãn thuốc hoặc hỏi cán bộ khuyến nông."
)

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

HAU_TO_TIEN = "VNĐ"  


def dinh_dang_vnd(so):
    """Định dạng tiền Việt Nam: 25000 -> '25.000 VNĐ' (dấu chấm ngăn cách hàng nghìn)."""
    if so is None:
        so = 0
    try:
        gia_tri = int(round(float(so)))
    except (TypeError, ValueError):
        return str(so)
    return f"{gia_tri:,}".replace(",", ".") + f" {HAU_TO_TIEN}"


def doc_so_vnd(chuoi):
    """Đổi '25.000 VNĐ' / '25,000 đ' / '25000' về số nguyên 25000. Sai định dạng -> ValueError."""
    if isinstance(chuoi, (int, float)):
        return int(chuoi)
    s = re.sub(r"\s*(VNĐ|VND|đ|₫)\s*$", "", str(chuoi).strip(), flags=re.IGNORECASE)
    if not re.fullmatch(r"-?(\d+|\d{1,3}([.,]\d{3})+)", s):
        raise ValueError(f"Số tiền không hợp lệ: {chuoi!r}")
    return int(re.sub(r"[.,]", "", s))


_TT = {"text": "Đang tải thời tiết...", "han": 0.0, "dang_tai": False}

def phong_to_cua_so(root):
    """Mở cửa sổ ở chế độ phóng to ngay từ đầu (vẫn có thanh tiêu đề, bấm khôi phục về kích thước cũ)."""
    try:
        root.state("zoomed")  # Windows
    except tk.TclError:
        try:
            root.attributes("-zoomed", True)  # Linux
        except tk.TclError:
            root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")


def mo_ta_thoi_tiet(ma):
    if ma == 0:
        return "Trời quang"
    if ma in (1, 2):
        return "Ít mây"
    if ma == 3:
        return "Nhiều mây"
    if ma in (45, 48):
        return "Sương mù"
    if 51 <= ma <= 57:
        return "Mưa phùn"
    if 61 <= ma <= 67:
        return "Mưa"
    if 80 <= ma <= 82:
        return "Mưa rào"
    if ma in (95, 96, 99):
        return "Dông"
    return "Không rõ"


def _tai_thoi_tiet():
    try:
        tham_so = urllib.parse.urlencode({
            "latitude": VI_DO,
            "longitude": KINH_DO,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "timezone": "Asia/Bangkok",
        })
        url = "https://api.open-meteo.com/v1/forecast?" + tham_so
        with urllib.request.urlopen(url, timeout=8) as r:
            c = json.load(r)["current"]
        _TT["text"] = (f"{TEN_DIA_DIEM} {c['temperature_2m']:.0f}°C · "
                       f"{mo_ta_thoi_tiet(c['weather_code'])} · "
                       f"Ẩm {c['relative_humidity_2m']:.0f}% · "
                       f"Gió {c['wind_speed_10m']:.0f}km/h")
        _TT["han"] = time.time() + THOI_GIAN_LAM_MOI_TT
    except Exception:
        _TT["text"] = f"{TEN_DIA_DIEM}: không lấy được thời tiết"
        _TT["han"] = time.time() + THOI_GIAN_THU_LAI_TT
    finally:
        _TT["dang_tai"] = False


def _can_tai_thoi_tiet():
    if not _TT["dang_tai"] and time.time() >= _TT["han"]:
        _TT["dang_tai"] = True
        threading.Thread(target=_tai_thoi_tiet, daemon=True).start()


def thoi_tiet_hien_tai():
    return _TT["text"]


class ThoiTietDongHo(tk.Frame):
    def __init__(self, parent, bg="#BEF0FF", fg="black"):
        super().__init__(parent, bg=bg)
        self._after_id = None
        self.lbl_gio = tk.Label(self, bg=bg, fg=fg, font=("Segoe UI", 10, "bold"), anchor="w")
        self.lbl_gio.pack(anchor="w")
        self.lbl_tt = tk.Label(self, bg=bg, fg=fg, font=("Segoe UI", 9), anchor="w")
        self.lbl_tt.pack(anchor="w")
        self._cap_nhat()

    def _cap_nhat(self):
        try:
            if not self.winfo_exists():
                return
            bay_gio = datetime.datetime.now()
            self.lbl_gio.config(
                text=f"🕒 {bay_gio:%H:%M:%S} · {THU[bay_gio.weekday()]}, {bay_gio:%d/%m/%Y}")
            self.lbl_tt.config(text="🌤 " + _TT["text"])
            _can_tai_thoi_tiet()
            self._after_id = self.after(1000, self._cap_nhat)
        except tk.TclError:
            pass

    def destroy(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
        super().destroy()


def chia_do_rong_cot(rong_tu_nhien, kha_dung, toi_thieu=40):
    """Chia độ rộng cho các cột.

    - Đủ chỗ: mỗi cột vừa khít nội dung, phần thừa chia ĐỀU cho mọi cột.
    - Thiếu chỗ: cột ngắn giữ nguyên, các cột dài bị thu lại theo tỉ lệ (tránh cắt cột ngắn).
    """
    n = len(rong_tu_nhien)
    if n == 0:
        return []
    tong = sum(rong_tu_nhien)
    if tong <= kha_dung:
        them = (kha_dung - tong) / n
        return [w + them for w in rong_tu_nhien]

    ket_qua = [0.0] * n
    chua_chia = list(range(n))
    con_lai = float(kha_dung)
    while chua_chia:
        chia_deu = con_lai / len(chua_chia)
        ngan = [i for i in chua_chia if rong_tu_nhien[i] <= chia_deu]
        if not ngan:
            tong_con = sum(rong_tu_nhien[i] for i in chua_chia)
            for i in chua_chia:
                ket_qua[i] = con_lai * rong_tu_nhien[i] / tong_con
            break
        for i in ngan:
            ket_qua[i] = rong_tu_nhien[i]
            con_lai -= rong_tu_nhien[i]
            chua_chia.remove(i)
    return [max(w, toi_thieu) for w in ket_qua]


class BangDuLieu(ttk.Treeview):
    """Treeview tự căn độ rộng cột theo nội dung (tiêu đề + dữ liệu), phần thừa chia đều.

    Tự cập nhật khi thêm/sửa/xóa dòng và khi đổi kích thước cửa sổ. Dùng thay cho ttk.Treeview.
    """

    LE_O = 20  # khoảng đệm (px) cho mỗi ô, tránh chữ sát mép

    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self._dang_cho = False
        self._rong_cu = 0
        self.bind("<Configure>", self._khi_doi_kich_thuoc, add="+")

    # --- các thao tác làm thay đổi dữ liệu -> căn lại cột ---
    def insert(self, parent, index, iid=None, **kw):
        ket_qua = super().insert(parent, index, iid, **kw)
        self.can_cot_sau()
        return ket_qua

    def item(self, item, option=None, **kw):
        ket_qua = super().item(item, option, **kw)
        if kw:  # có sửa dữ liệu (chỉ đọc thì bỏ qua)
            self.can_cot_sau()
        return ket_qua

    def delete(self, *items):
        super().delete(*items)
        self.can_cot_sau()

    def _khi_doi_kich_thuoc(self, event):
        if event.width != self._rong_cu:
            self._rong_cu = event.width
            self.can_cot_sau()

    def can_cot_sau(self):
        if not self._dang_cho:
            self._dang_cho = True
            self.after_idle(self._chay_can_cot)

    def _chay_can_cot(self):
        self._dang_cho = False
        try:
            if self.winfo_exists():
                self.can_cot()
        except tk.TclError:
            pass

    def _lay_font(self, ten_style, mac_dinh):
        try:
            mo_ta = ttk.Style(self).lookup(ten_style, "font") or mac_dinh
            return tkfont.Font(root=self, font=mo_ta)
        except tk.TclError:
            return tkfont.Font(root=self, font=mac_dinh)

    def can_cot(self):
        cot = self.cget("columns")
        if isinstance(cot, str):
            cot = (cot,)
        if not cot:
            return
        kha_dung = self.winfo_width() - 4
        if kha_dung < 100:  # bảng chưa được hiển thị xong, đợi sự kiện <Configure>
            return

        font_dong = self._lay_font("Treeview", "TkDefaultFont")
        font_tieu_de = self._lay_font("Treeview.Heading", "TkHeadingFont")

        rong = [font_tieu_de.measure(str(self.heading(c, "text"))) + self.LE_O for c in cot]
        for iid in self.get_children():
            for i, gia_tri in enumerate(self.item(iid, "values")):
                if i < len(rong):
                    rong[i] = max(rong[i], font_dong.measure(str(gia_tri)) + self.LE_O)

        for c, w in zip(cot, chia_do_rong_cot(rong, kha_dung)):
            self.column(c, width=int(w), minwidth=40)


class ChatBox(tk.Frame):

    def __init__(self, parent, thanh_trang_thai=None, rong=330, cao=430):
        super().__init__(parent, bg="#2B7EF3", bd=2, relief="ridge", width=rong, height=cao)
        self.pack_propagate(False)
        self.thanh = thanh_trang_thai
        self.hang_doi = queue.Queue()
        self.lich_su = []
        self.dang_cho = False
        self._after_id = None  # Lưu ID scheduled call để hủy khi đóng giao diện

        tieu_de = tk.Frame(self, bg="#2B7EF3")
        tieu_de.pack(fill="x")
        tk.Label(tieu_de, text="💬 Trợ lý cửa hàng", bg="#2B7EF3", fg="white",
                 font=("Times New Roman", 13, "bold")).pack(side="left", padx=8, pady=4)
        tk.Button(tieu_de, text="✕", bg="#2B7EF3", fg="white", bd=0, activebackground="#BEF0FF",
                  font=("Segoe UI", 11, "bold"), command=self.an).pack(side="right", padx=6)

        o_nhap = tk.Frame(self, bg="#BEF0FF")
        o_nhap.pack(side="bottom", fill="x")
        self.entry = tk.Entry(o_nhap, font=("Times New Roman", 13))
        self.entry.pack(side="left", fill="x", expand=True, padx=6, pady=6, ipady=3)
        self.entry.bind("<Return>", lambda e: self.gui())
        tk.Button(o_nhap, text="Gửi", font=("Times New Roman", 12, "bold"), bg="#2B7EF3", fg="white",
                  width=6, command=self.gui).pack(side="right", padx=6, pady=6)

        khung_text = tk.Frame(self, bg="white")
        khung_text.pack(fill="both", expand=True)
        thanh_cuon = tk.Scrollbar(khung_text)
        thanh_cuon.pack(side="right", fill="y")
        self.text = tk.Text(khung_text, wrap="word", state="disabled", font=("Times New Roman", 12),
                            bg="white", yscrollcommand=thanh_cuon.set, padx=8, pady=6)
        self.text.pack(fill="both", expand=True)
        thanh_cuon.config(command=self.text.yview)
        self.text.tag_config("ban", foreground="#0B4FBF", font=("Times New Roman", 12, "bold"),
                             justify="right", spacing1=6)
        self.text.tag_config("bot", foreground="black", spacing1=6)

        self._them_tin("Trợ lý", "Xin chào! Bạn có thể hỏi giá/tồn kho thuốc, giờ, thời tiết"
                                 + (" hoặc bất kỳ câu hỏi nào." if GEMINI_API_KEY else "."), "bot")
        self._after_id = self.after(200, self._doc_hang_doi)

    def hien(self):
        y = -(self.thanh.winfo_height() + 6) if self.thanh is not None else -10
        self.place(relx=1.0, rely=1.0, x=-8, y=y, anchor="se")
        self.lift()
        self.entry.focus_set()

    def an(self):
        self.place_forget()

    def toggle(self):
        if self.winfo_ismapped():
            self.an()
        else:
            self.hien()

    def _them_tin(self, ten, noi_dung, tag):
        self.text.config(state="normal")
        self.text.insert("end", f"{ten}: {noi_dung}\n", tag)
        self.text.config(state="disabled")
        self.text.see("end")

    def gui(self):
        cau = self.entry.get().strip()
        if not cau or self.dang_cho:
            return
        self.entry.delete(0, "end")
        self._them_tin("Bạn", cau, "ban")

        if GEMINI_API_KEY:
            self.dang_cho = True
            self._them_tin("Trợ lý", "Đang trả lời...", "bot")
            threading.Thread(target=self._hoi_gemini, args=(cau,), daemon=True).start()
        else:
            self._them_tin("Trợ lý", self._tra_loi_noi_bo(cau), "bot")

    def _hoi_gemini(self, cau):
        try:
            self.lich_su.append({"role": "user", "parts": [{"text": cau}]})
            body = {
                "system_instruction": {"parts": [{"text": HE_THONG_CHAT}]},
                "contents": self.lich_su[-10:],
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY},
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                du_lieu = json.load(r)
            tra_loi = du_lieu["candidates"][0]["content"]["parts"][0]["text"].strip()
            self.lich_su.append({"role": "model", "parts": [{"text": tra_loi}]})
            self.hang_doi.put(tra_loi)
        except Exception as e:
            if self.lich_su and self.lich_su[-1]["role"] == "user":
                self.lich_su.pop()
            self.hang_doi.put(f"(Lỗi kết nối Gemini: {e})")

    def _doc_hang_doi(self):
        try:
            if not self.winfo_exists():
                return
            try:
                while True:
                    tra_loi = self.hang_doi.get_nowait()
                    self.dang_cho = False
                    self.text.config(state="normal")
                    vi_tri = self.text.search("Trợ lý: Đang trả lời...", "end-2l linestart", "end")
                    if vi_tri:
                        self.text.delete(vi_tri, f"{vi_tri} lineend+1c")
                    self.text.config(state="disabled")
                    self._them_tin("Trợ lý", tra_loi, "bot")
            except queue.Empty:
                pass
            self._after_id = self.after(200, self._doc_hang_doi)
        except tk.TclError:
            pass

    def destroy(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
        super().destroy()

    def _tra_loi_noi_bo(self, cau):
        c = cau.lower()
        if any(t in c for t in ("xin chào", "chào", "hello", "hi ")) and len(c) < 15:
            return "Chào bạn! Mình có thể giúp tra giá/tồn kho thuốc, xem giờ và thời tiết."
        if "thời tiết" in c or "nhiệt độ" in c or "trời" in c:
            return thoi_tiet_hien_tai()
        if "mấy giờ" in c or "giờ" in c or "ngày" in c:
            bay_gio = datetime.datetime.now()
            return f"Bây giờ là {bay_gio:%H:%M:%S}, {THU[bay_gio.weekday()]} {bay_gio:%d/%m/%Y}."

        tu_bo = {"giá", "tồn", "kho", "còn", "bao", "nhiêu", "của", "thuốc", "hỏi", "cho", "tôi",
                 "là", "không", "bán", "hàng", "xem", "tra", "cứu", "mình", "?", "gì", "nào"}
        tu_khoa = " ".join(w for w in c.replace("?", " ").split() if w not in tu_bo)
        if not tu_khoa:
            return ("Bạn hãy gõ tên thuốc để mình tra giá và số lượng tồn, "
                    "ví dụ: \"giá Regent\".")
        try:
            from DatabaseQLND import get_connection
            conn = get_connection()
            if conn is None:
                return "Không kết nối được cơ sở dữ liệu để tra cứu."
            cur = conn.cursor()
            cur.execute("SELECT tenthuoc, donvitinh, soluongton, dongiaban FROM thuoc "
                        "WHERE tenthuoc LIKE %s LIMIT 5", (f"%{tu_khoa}%",))
            kq = cur.fetchall()
            conn.close()
        except Exception as e:
            return f"Lỗi tra cứu: {e}"
        if not kq:
            return (f"Không tìm thấy thuốc nào khớp \"{tu_khoa}\". "
                    "Để hỏi các câu hỏi khác, hãy cấu hình GEMINI_API_KEY.")
        dong = [f"- {ten}: giá {dinh_dang_vnd(gia)}/{dvt}, tồn {ton}" for ten, dvt, ton, gia in kq] # type: ignore
        return "Kết quả tra cứu:\n" + "\n".join(dong)


def gan_tien_ich(cua_so, chat=False, bg="#BEF0FF", fg="black"):
    thanh = tk.Frame(cua_so, bg=bg, bd=1, relief="groove")
    thanh.pack(side="bottom", fill="x")
    ThoiTietDongHo(thanh, bg=bg, fg=fg).pack(side="left", padx=8, pady=2)

    if chat:
        hop_chat = ChatBox(cua_so, thanh_trang_thai=thanh)
        tk.Button(thanh, text="💬 Chat", font=("Times New Roman", 13, "bold"), bg="#2B7EF3", fg="white",
                  width=9, command=hop_chat.toggle).pack(side="right", padx=10, pady=4)
    return thanh