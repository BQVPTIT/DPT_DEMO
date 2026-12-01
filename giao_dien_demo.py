import os
import inspect
import colorsys
import tempfile
import tkinter as tk
from tkinter import filedialog
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageTk

import xu_ly_anh as XL
import tien_xu_ly as TXL
import trich_rut as TR
import tim_kiem as TK
import csdl as CSDL

NEN = "#FFFBEB"
THE = "#FFFFFF"
VIEN = "#FDE68A"
NEN_TAB = "#FEF08A"
NHAN = "#A16207"
NEN_BEN = "#FACC15"
CHU_TAB = "#422006"
CHU = "#111827"
XAM = "#6B7280"
LOI = "#B91C1C"
F_CHU = ("Segoe UI", 10)
F_DAM = ("Segoe UI", 10, "bold")
F_XAM = ("Segoe UI", 8)
F_TIEU_DE = ("Segoe UI", 12, "bold")
F_SO = ("Segoe UI", 20, "bold")
DEM = 16

TEN_BO = {"hinh_hoc": "Hình học", "ket_cau": "Kết cấu", "mau_sac": "Color Histogram"}
KY_HIEU_BO = {"hinh_hoc": "D_hh", "ket_cau": "D_kc", "mau_sac": "D_ms"}
MAU_BO = {"hinh_hoc": "#257DE0", "ket_cau": "#F47230", "mau_sac": "#00B894"}
LOI_BO = {"hinh_hoc": "dáng mặt", "ket_cau": "kết cấu bề mặt", "mau_sac": "màu da"}
LOI_DAC_TRUNG = {0: "khung mặt", 1: "quai hàm", 2: "khoảng cách hai mắt", 3: "độ rộng cánh mũi", 4: "chiều cao mũi",
                 5: "vùng cằm – miệng", 6: "lông mày"}
NGUONG_GIONG = 90.0
MO_TA = {0: ("mặt dài, hẹp", "mặt rộng"), 1: ("hàm rộng gần bằng gò má", "hàm thon về phía cằm"),
         2: ("hai mắt gần nhau", "hai mắt xa nhau"), 3: ("cánh mũi hẹp", "cánh mũi rộng"),
         4: ("mũi ngắn", "mũi dài"), 5: ("vùng cằm – miệng nhẵn", "vùng cằm – miệng nhiều chi tiết"),
         6: ("lông mày thưa", "lông mày rậm")}
CONG_THUC = ["d(P0,P16) / dY(P27,P8)", "d(P0,P16) / d(P4,P12)", "d(hai tâm mắt) / d(P0,P16)",
             "d(P31,P35) / d(hai tâm mắt)", "dY(P27,P33) / dY(P27,P8)",
             "phương sai mã LBP vùng cằm – miệng: (1/N)·Σ(c_i − μ)²",
             "số điểm sợi lông / số điểm vùng lông mày (tối ≤ ngưỡng Otsu, LBP ≠ 0, 255)"]
DOAN_DO = [("d(P0,P16)", "#d62728", "rộng mặt"), ("dY(P27,P8)", "#9467bd", "cao mặt, gốc mũi – cằm"),
           ("d(P4,P12)", "#8c564b", "rộng quai hàm"), ("d(hai tâm mắt)", "#1f77b4", "khoảng cách hai mắt"),
           ("d(P31,P35)", "#e377c2", "rộng cánh mũi"), ("dY(P27,P33)", "#17a2b8", "cao mũi")]
VUNG = {"cam": ("X5 · vùng cằm – miệng (P33, P54, P12, P8, P4, P48)", "#1e5aff"),
        "long_may": ("X6 · hộp lông mày (P17 – P21, P22 – P26)", "#ff8c00"),
        "da": ("X7 – X38 · da hai má + trán", "#00aa00")}
CAT_MAT = (40, 28, 216, 204)
CO_MINH_HOA = 260

LY_DO = {"khong phai JPG": "Tệp không phải ảnh JPG (hệ thống chỉ dùng định dạng JPG).",
         "khong doc duoc": "Không đọc được tệp ảnh.",
         "sai kich thuoc/so kenh": "Ảnh không đúng 256 × 256 × 3 kênh màu.",
         "anh mo": "Ảnh mờ: độ nét {do_net} nhỏ hơn ngưỡng 20.",
         "so khuon mat khac 1": "Không tìm thấy đúng một khuôn mặt trong ảnh{so_mat}.",
         "diem moc khong on dinh": "Điểm mốc không ổn định: độ lệch {lech_moc} từ ngưỡng 0,08 trở lên."}

DS_TAB = [("tim_kiem", "Tìm kiếm"), ("tien_xu_ly", "Tiền xử lý"),
          ("dac_trung", "Đặc trưng"), ("so_sanh", "So sánh từng bước")]


def so(x, n=4):
    return f"{x:.{n}f}".replace(".", ",")


def noi_loi(ds):
    return ds[0] if len(ds) == 1 else ", ".join(ds[:-1]) + " và " + ds[-1]


def so_x(k, x):
    return so(x, 1) if k == 5 else so(x, 3)


def o_mau(k):
    i, j = divmod(k, TR.SO_O_S)
    h = f"H {i * 5}° – {i * 5 + 5}°" if 0 < i < TR.SO_O_H - 1 else ("H 0° – 5° (cả ≥ 330°)" if i == 0 else "H 35° – 330°")
    s = [f"{x:g}".replace(".", ",") for x in (j * 0.25, j * 0.25 + 0.25)]
    return f"{h}, S {s[0]} – {s[1]}"


def mau_o(k):
    i, j = divmod(k, TR.SO_O_S)
    h = 37.5 if i == TR.SO_O_H - 1 else i * 5 + 2.5
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, j * 0.25 + 0.125, 0.85)
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def rgb_hex(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ve_duong_do(anh, moc):
    hinh = Image.fromarray(anh)
    but = ImageDraw.Draw(hinh)
    trai, phai = XL.tam_hai_mat(moc)
    x27 = moc[27, 0]
    doan = [(moc[0], moc[16]), ((x27, moc[27, 1]), (x27, moc[8, 1])), (moc[4], moc[12]), (trai, phai),
            (moc[31], moc[35]), ((x27 + 9, moc[27, 1]), (x27 + 9, moc[33, 1]))]
    for (a, b), (_, mau, _) in zip(doan, DOAN_DO):
        but.line([tuple(a), tuple(b)], fill=rgb_hex(mau), width=2)
    try:
        f = ImageFont.truetype("arial.ttf", 8)
    except OSError:
        f = ImageFont.load_default()
    for k in (0, 4, 8, 12, 16, 27, 31, 33, 35):
        x, y = moc[k]
        but.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 0), outline=(0, 0, 0))
        but.text((x + 3, y - 9), str(k), fill=(0, 0, 0), font=f)
    for p in (trai, phai):
        but.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=(255, 255, 0), outline=(0, 0, 0))
    return hinh


def ve_vung(anh, moc, ds_vung):
    hinh = anh.astype(np.float64)
    co_du_lieu = ~(anh == 255).all(axis=2)
    lm = TR.vung_long_may(moc)
    mat_na = {"cam": TR.vung_cam(moc), "long_may": lm[0] | lm[1], "da": TR.vung_da(moc)}
    for ten in ds_vung:
        m = mat_na[ten] & co_du_lieu
        hinh[m] = 0.5 * hinh[m] + 0.5 * np.array(rgb_hex(VUNG[ten][1]))
    return Image.fromarray(np.clip(np.round(hinh), 0, 255).astype(np.uint8))


def nguon(*ds_ham):
    return "Nguồn:  " + "   ·   ".join(vi_tri_ham(h) for h in ds_ham)


def vi_tri_ham(h):
    return f"{os.path.basename(inspect.getsourcefile(h))} · {h.__name__}() · dòng {inspect.getsourcelines(h)[1]}"


class UngDung:
    def __init__(self, cua_so):
        self.cua_so = cua_so
        cua_so.title("Tìm ảnh chân dung tương đồng")
        cua_so.geometry(f"{min(1560, cua_so.winfo_screenwidth() - 40)}x"
                        f"{min(900, cua_so.winfo_screenheight() - 80)}+10+10")
        cua_so.configure(bg=NEN)
        self.ds_ma, X_csdl = TK.doc_vector_csdl()
        self.vi_tri = {m: i for i, m in enumerate(self.ds_ma)}
        self.tt = CSDL.doc_thuoc_tinh()
        self.khac_biet = [k for k in range(7) if self.tt[k]["vai_tro"] == "khac_biet"]
        self.trung_binh = X_csdl.mean(axis=0)
        TXL.tim_diem_moc(np.zeros((64, 64), dtype=np.uint8))
        self.ket_qua = None
        self.loi = None
        self.chon = 0
        self.giu = {}

        ben = tk.Frame(cua_so, bg=NEN_BEN)
        ben.pack(side="left", fill="y")
        tk.Label(ben, text="Tìm ảnh\nchân dung", bg=NEN_BEN, fg=CHU, font=("Segoe UI", 16, "bold"),
                 justify="left", anchor="w", padx=DEM, pady=20).pack(fill="x")
        self.nut_tab = {}
        for ma, ten in DS_TAB:
            o = tk.Label(ben, text=ten, bg=NEN_BEN, fg=CHU_TAB, font=F_DAM, anchor="w", padx=DEM, pady=14,
                         cursor="hand2")
            o.pack(fill="x")
            o.bind("<Button-1>", lambda e, m=ma: self.chuyen_tab(m))
            self.nut_tab[ma] = o
        tk.Label(ben, text=f"CSDL: {len(self.ds_ma)} ảnh\n{len(TR.TEN_COT)} đặc trưng", bg=NEN_BEN, fg=CHU_TAB,
                 font=F_CHU, justify="left", anchor="w", padx=DEM, pady=DEM).pack(side="bottom", fill="x")

        than = tk.Frame(cua_so, bg=NEN)
        than.pack(side="left", fill="both", expand=True)
        self.trang = {ma: self.trang_cuon(than) for ma, _ in DS_TAB}
        self.ve = {"tim_kiem": lambda: None, "tien_xu_ly": self.ve_tien_xu_ly, "dac_trung": self.ve_dac_trung,
                   "so_sanh": self.ve_so_sanh}
        cua_so.bind_all("<MouseWheel>", self.cuon_chuot)
        self.tab_hien = None
        self.dung_tab_tim_kiem()
        self.chuyen_tab("tim_kiem")

    def trang_cuon(self, cha):
        ngoai = tk.Frame(cha, bg=NEN)
        canvas = tk.Canvas(ngoai, bg=NEN, highlightthickness=0)
        cuon = tk.Scrollbar(ngoai, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=cuon.set)
        cuon.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        trong = tk.Frame(canvas, bg=NEN)
        cua = canvas.create_window((0, 0), window=trong, anchor="nw")
        trong.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(cua, width=e.width))
        return dict(ngoai=ngoai, canvas=canvas, trong=trong)

    def cuon_chuot(self, e):
        c = self.trang[self.tab_hien]["canvas"]
        if c.bbox("all") and c.bbox("all")[3] > c.winfo_height():
            c.yview_scroll(-3 * int(e.delta / 120), "units")

    def chuyen_tab(self, ma):
        for m, o in self.nut_tab.items():
            o.configure(bg=THE if m == ma else NEN_BEN, fg=NHAN if m == ma else CHU_TAB)
        if self.tab_hien:
            self.trang[self.tab_hien]["ngoai"].pack_forget()
        self.tab_hien = ma
        self.trang[ma]["ngoai"].pack(fill="both", expand=True)
        self.ve[ma]()
        self.trang[ma]["canvas"].yview_moveto(0)

    def xoa(self, khung, ma_tab=None):
        for w in khung.winfo_children():
            w.destroy()
        if ma_tab:
            self.giu[ma_tab] = []

    def the(self, cha, tieu_de=None, dem=DEM):
        ngoai = tk.Frame(cha, bg=VIEN, padx=1, pady=1)
        trong = tk.Frame(ngoai, bg=THE, padx=dem, pady=dem)
        trong.pack(fill="both", expand=True)
        if tieu_de:
            tk.Label(trong, text=tieu_de, bg=THE, fg=CHU, font=F_TIEU_DE, anchor="w").pack(fill="x", pady=(0, 8))
        return ngoai, trong

    def chu(self, cha, chu, font=F_CHU, fg=CHU, bg=THE, **tuy_chon):
        return tk.Label(cha, text=chu, font=font, fg=fg, bg=bg, anchor="w", justify="left", **tuy_chon)

    def xam(self, cha, chu, bg=THE, **tuy_chon):
        return self.chu(cha, chu, font=F_XAM, fg=XAM, bg=bg, **tuy_chon)

    def nut(self, cha, chu, lenh, chinh=False):
        bao = tk.Frame(cha, bg=NHAN if chinh else VIEN, padx=1, pady=1)
        tk.Button(bao, text=chu, command=lenh, relief="flat", bd=0, cursor="hand2", font=F_DAM if chinh else F_CHU,
                  bg=NHAN if chinh else THE, fg="white" if chinh else CHU,
                  activebackground="#854D0E" if chinh else NEN, activeforeground="white" if chinh else CHU,
                  padx=10, pady=5, anchor="w").pack(fill="x")
        return bao

    def anh(self, hinh, co, ma_tab):
        if isinstance(hinh, str):
            hinh = Image.open(hinh).convert("RGB")
        elif isinstance(hinh, np.ndarray):
            hinh = Image.fromarray(hinh)
        anh_tk = ImageTk.PhotoImage(hinh.resize((co, co)))
        self.giu.setdefault(ma_tab, []).append(anh_tk)
        return anh_tk

    def dung_tab_tim_kiem(self):
        trong = self.trang["tim_kiem"]["trong"]
        ngoai, t = self.the(trong, "Ảnh đầu vào")
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        cot_nut = tk.Frame(t, bg=THE)
        cot_nut.pack(side="left", anchor="n")
        hang = tk.Frame(cot_nut, bg=THE)
        hang.pack(fill="x", pady=(6, 0))
        self.nut(hang, "Tải ảnh…", self.tai_anh_len).pack(side="left", fill="x", expand=True, padx=(0, 3))
        self.nut(hang, "Chọn từ CSDL…", self.chon_trong_csdl).pack(side="left", fill="x", expand=True, padx=(3, 0))
        self.khung_truy_van = tk.Frame(t, bg=THE)
        self.khung_truy_van.pack(side="left", fill="both", expand=True, padx=(2 * DEM, 0))

        ngoai, t = self.the(trong, "5 ảnh giống nhất (S giảm dần)")
        ngoai.pack(fill="x", padx=DEM, pady=DEM)
        self.khung_ket_qua = tk.Frame(t, bg=THE)
        self.khung_ket_qua.pack(fill="both", expand=True)
        self.chu(self.khung_ket_qua, "Chọn một ảnh để chạy tìm kiếm.", fg=XAM).pack(fill="x")

    def tai_anh_len(self):
        tep = filedialog.askopenfilename(title="Chọn ảnh chân dung",
                                          filetypes=[("Ảnh JPG", "*.jpg *.jpeg *.JPG *.JPEG"), ("Tất cả tệp", "*.*")])
        if tep:
            self.tim(tep)

    def chon_trong_csdl(self):
        tep = filedialog.askopenfilename(title="Chọn ảnh trong CSDL", initialdir=XL.THU_MUC_ANH_GOC,
                                          filetypes=[("Ảnh JPG", "*.jpg")])
        if tep:
            ma = os.path.splitext(os.path.basename(tep))[0]
            self.tim(tep, bo_qua=ma if ma in self.vi_tri else None)

    def tim(self, tep, bo_qua=None):
        self.xoa(self.khung_ket_qua)
        self.chu(self.khung_ket_qua, "Đang tiền xử lý và tìm kiếm…", fg=XAM).pack(fill="x")
        self.cua_so.config(cursor="watch")
        self.cua_so.update()
        try:
            r = dict(tep_goc=tep, tep=tep, bo_qua=bo_qua, kq={})
            self.ket_qua, self.loi, self.chon = None, None, 0
            rgb = TXL.doc_rgb(tep) if TXL.la_jpg(tep) else None
            r["co_goc"] = None if rgb is None else (rgb.shape[1], rgb.shape[0])
            if rgb is not None and rgb.ndim == 3 and rgb.shape[:2] != (XL.CANH_ANH, XL.CANH_ANH):
                tam = os.path.join(tempfile.gettempdir(), "dpt_demo_truy_van.jpg")
                ok, ly_do = TXL.lam_vuong(tep, tam)
                if not ok:
                    return self.bao_loi(ly_do, r)
                r["tep"] = tam
            kq = TXL.xu_ly_mot_anh(r["tep"], giu_trung_gian=True)
            r["kq"] = kq
            if not kq["dat"]:
                return self.bao_loi(kq["ly_do"], r)
            r["v"] = TR.trich_vector(kq["rgb"], kq["xam"], kq["moc"])
            r["xh"] = TK.xep_hang(r["v"], bo_qua=bo_qua)
            con = CSDL.ket_noi()
            r["anh_top"] = [CSDL.doc_anh(con, r["xh"]["ds_ma"][i]) for i in r["xh"]["top"]]
            con.close()
            self.ket_qua = r
            self.ve_tim_kiem(r)
        finally:
            self.cua_so.config(cursor="")

    def bao_loi(self, ly_do, r):
        kq = r["kq"]
        so_mat = kq.get("so_mat")
        self.loi = LY_DO.get(ly_do, ly_do).format(
            do_net=so(kq.get("do_net") or 0, 1), lech_moc=so(kq.get("lech_moc") or 0, 3),
            so_mat=f" (tìm thấy {so_mat} khuôn mặt)" if so_mat != "" and so_mat is not None else "")
        self.ve_tim_kiem(r)

    def cau_giong(self, i):
        xh = self.ket_qua["xh"]
        ty_le = {b: self.gan_hon(b, i) for b in TR.BO}
        giong = [LOI_BO[b] for b in TR.BO if ty_le[b] >= NGUONG_GIONG]
        dau = "Giống về " + noi_loi(giong) if giong else "Gần nhất về " + LOI_BO[max(ty_le, key=ty_le.get)]
        lech = {k: abs(xh["q"][k] - xh["Xn"][i, k]) for k in self.khac_biet}
        gan, xa = min(lech, key=lech.get), max(lech, key=lech.get)
        return f"{dau}; gần nhất ở {LOI_DAC_TRUNG[gan]}, khác nhất ở {LOI_DAC_TRUNG[xa]}."

    def gan_hon(self, b, i):
        xh = self.ket_qua["xh"]
        return 100.0 * float((xh["d_bo"][b][xh["con_lai"]] > xh["d_bo"][b][i]).mean())

    def ve_tim_kiem(self, r):
        self.xoa(self.khung_truy_van, "tim_kiem")
        self.xoa(self.khung_ket_qua)
        self.cua_so.update_idletasks()
        rong_the = (self.khung_ket_qua.winfo_width() - 4 * 10) // 5
        co = max(80, (rong_the - 2 * 11 - 6) // 2)
        k = self.khung_truy_van
        hang = tk.Frame(k, bg=THE)
        hang.pack(side="left", anchor="n")
        hinh = [r["tep"]] + ([r["kq"]["rgb"]] if r["kq"].get("dat") else [])
        for cot, h in enumerate(hinh):
            try:
                tk.Label(hang, image=self.anh(h, co, "tim_kiem"), bg=THE).grid(row=0, column=cot, padx=(0, 6))
            except Exception:
                self.chu(hang, "(không hiện được ảnh)", fg=XAM).grid(row=0, column=cot)
        cot_chu = tk.Frame(k, bg=THE)
        cot_chu.pack(side="left", anchor="n", fill="x", expand=True, padx=(DEM, 0))
        self.chu(cot_chu, os.path.basename(r["tep_goc"]), font=F_DAM).pack(fill="x")

        k = self.khung_ket_qua
        if self.loi:
            ngoai = tk.Frame(k, bg=LOI, padx=1, pady=1)
            ngoai.pack(fill="x")
            t = tk.Frame(ngoai, bg="#FEF2F2", padx=DEM, pady=DEM)
            t.pack(fill="x")
            self.chu(t, "Ảnh không đạt tiền xử lý", font=F_TIEU_DE, fg=LOI, bg="#FEF2F2").pack(fill="x")
            self.chu(t, self.loi, bg="#FEF2F2").pack(fill="x", pady=(4, 0))
            return

        xh = r["xh"]
        for h, i in enumerate(xh["top"]):
            k.columnconfigure(h, weight=1, uniform="the")
            ngoai, t = self.the(k, dem=10)
            ngoai.grid(row=0, column=h, sticky="nsew", padx=(0 if h == 0 else 10, 0))
            dong = tk.Frame(t, bg=THE)
            dong.pack(fill="x")
            self.chu(dong, f"#{h + 1}", font=("Segoe UI", 14, "bold"), fg=NHAN).pack(side="left")
            self.chu(dong, f"  {xh['ds_ma'][i]}", font=F_DAM).pack(side="left")
            hai_anh = tk.Frame(t, bg=THE)
            hai_anh.pack(fill="x", pady=(6, 0))
            for cot, duong_dan in enumerate((CSDL.duong_dan_day_du(r["anh_top"][h]["duong_dan"]),
                                             os.path.join(XL.THU_MUC_DA_CAN_CHINH, xh["ds_ma"][i] + ".jpg"))):
                tk.Label(hai_anh, image=self.anh(duong_dan, co, "tim_kiem"), bg=THE).grid(
                    row=0, column=cot, padx=(0, 6 if cot == 0 else 0))
            self.chu(t, f"S = {so(xh['S'][i])}", font=F_SO).pack(fill="x", pady=(6, 0))
            self.xam(t, f"D = {so(xh['D'][i])}").pack(fill="x")
            self.chu(t, self.cau_giong(i), font=F_DAM, wraplength=2 * co).pack(fill="x", pady=(6, 2))
            for b in TR.BO:
                d = tk.Frame(t, bg=THE)
                d.pack(fill="x", pady=(4, 0))
                tk.Frame(d, bg=MAU_BO[b], width=10, height=10).pack(side="left", padx=(0, 5))
                self.chu(d, f"{TEN_BO[b]}  {KY_HIEU_BO[b]} = {so(xh['d_bo'][b][i])}", font=F_XAM, fg=CHU,
                         wraplength=2 * co - 24).pack(side="left")
            self.nut(t, "Xem chi tiết →", lambda j=h: self.xem_chi_tiet(j)).pack(fill="x", pady=(8, 0))

    def xem_chi_tiet(self, j):
        self.chon = j
        self.chuyen_tab("so_sanh")

    def anh_vua(self, tep, co, ma_tab):
        hinh = Image.open(tep).convert("RGB")
        hinh.thumbnail((co, co))
        nen = Image.new("RGB", (co, co), "white")
        nen.paste(hinh, ((co - hinh.width) // 2, (co - hinh.height) // 2))
        return self.anh(nen, co, ma_tab)

    def ve_tien_xu_ly(self):
        trong = self.trang["tien_xu_ly"]["trong"]
        self.xoa(trong, "tien_xu_ly")
        if self.ket_qua is None:
            ngoai, t = self.the(trong)
            ngoai.pack(fill="x", padx=DEM, pady=DEM)
            self.chu(t, "Chọn ảnh ở tab Tìm kiếm trước.", font=F_TIEU_DE, fg=XAM).pack(fill="x")
            return
        r = self.ket_qua
        kq, tg = r["kq"], r["kq"]["trung_gian"]
        lam_vuong = r["tep"] != r["tep_goc"]
        self.cua_so.update_idletasks()
        rong = max(self.trang["tien_xu_ly"]["canvas"].winfo_width(), 900) - 4 * DEM - 4
        so_o = 7 if lam_vuong else 6
        co = min(220, (rong - (so_o - 1) * 12) // so_o - 6)
        k = co / XL.CANH_ANH

        L = np.abs(XL.loc_laplace(tg["xam_tho"]))
        L = np.pad(np.clip(L / max(np.percentile(L, 99), 1e-9) * 255, 0, 255), 1).astype(np.uint8)
        b4 = Image.fromarray(tg["rgb_tho"]).resize((co, co))
        but = ImageDraw.Draw(b4)
        l, t_, rr, b = [c * k for c in tg["khung"]]
        but.rectangle([l, t_, rr, b], outline=(202, 138, 4), width=2)
        for x, y in tg["moc_tho"] * k:
            but.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(220, 38, 38))
        b5 = Image.fromarray(tg["rgb_can_chinh"]).resize((co, co))
        but = ImageDraw.Draw(b5)
        y = XL.MAT_Y * k
        for x0 in range(0, co, 8):
            but.line([x0, y, x0 + 4, y], fill=(202, 138, 4), width=1)
        for x in (XL.MAT_X - XL.D_MAT / 2, XL.MAT_X + XL.D_MAT / 2):
            but.ellipse([x * k - 3, y - 3, x * k + 3, y + 3], outline=(220, 38, 38), width=2)

        o = [("B1 · Đọc, kiểm tra", r["tep"], TXL.doc_rgb),
             ("B2 · Ảnh xám", np.round(tg["xam_tho"]).astype(np.uint8), XL.chuyen_xam),
             ("B3 · Độ nét", L, XL.phuong_sai_laplace),
             ("B4 · Khuôn mặt, 68 điểm mốc", b4, TXL.tim_diem_moc),
             ("B5 · Căn chỉnh", b5, XL.can_chinh_anh),
             ("B6 · Lọc nền", kq["rgb"], TXL.mat_na_khuon_mat)]
        if lam_vuong:
            o.insert(0, ("Làm vuông", None, TXL.lam_vuong))

        ngoai, t = self.the(trong, "Ảnh sau từng bước")
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        hang = tk.Frame(t, bg=THE)
        hang.pack(anchor="w")
        for cot, (ten, hinh, ham) in enumerate(o):
            hang.columnconfigure(cot, minsize=co)
            self.chu(hang, ten, font=F_DAM, wraplength=co).grid(row=0, column=cot, sticky="sw", padx=(0 if cot == 0 else 12, 0))
            anh_tk = self.anh_vua(r["tep_goc"], co, "tien_xu_ly") if hinh is None else self.anh(hinh, co, "tien_xu_ly")
            tk.Label(hang, image=anh_tk, bg=THE, highlightthickness=1, highlightbackground=VIEN).grid(
                row=1, column=cot, sticky="w", padx=(0 if cot == 0 else 12, 0), pady=4)
            self.chu(hang, vi_tri_ham(ham), font=F_XAM, fg=NHAN, wraplength=co).grid(row=3, column=cot, sticky="nw",
                                                                        padx=(0 if cot == 0 else 12, 0), pady=(4, 0))

        ngoai, t = self.the(trong, "Số liệu kiểm tra")
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        luoi = tk.Frame(t, bg=THE)
        luoi.pack(fill="x")
        so_lieu = [("Độ nét (B3)", so(kq["do_net"], 1)), ("Số khuôn mặt (B4)", str(kq["so_mat"])),
                   ("Độ lệch điểm mốc (B4)", so(kq["lech_moc"], 3)),
                   ("Góc nghiêng hai mắt (B5)", so(kq["goc_nghieng"], 1) + "°"),
                   ("Hệ số co giãn (B5)", so(kq["he_so"], 3))]
        for cot, (ten, gia_tri) in enumerate(so_lieu):
            luoi.columnconfigure(cot, weight=1, uniform="so")
            o_ngoai, o_t = self.the(luoi, dem=12)
            o_ngoai.grid(row=0, column=cot, sticky="nsew", padx=(0 if cot == 0 else 10, 0))
            self.xam(o_t, ten).pack(fill="x")
            self.chu(o_t, gia_tri, font=("Segoe UI", 22, "bold")).pack(fill="x")

    def thanh(self, cha, x_chuan, tb_chuan, mau, rong=170, cao=16):
        cv = tk.Canvas(cha, width=rong, height=cao, bg=THE, highlightthickness=0)
        cv.create_rectangle(0, 4, rong, cao - 4, fill=VIEN, outline="")
        cv.create_rectangle(0, 4, rong * x_chuan, cao - 4, fill=mau, outline="")
        cv.create_line(rong * tb_chuan, 0, rong * tb_chuan, cao, fill=CHU, width=2)
        return cv

    def chu_giai(self, cha, ds, rong):
        for chu, mau in ds:
            d = tk.Frame(cha, bg=THE)
            d.pack(fill="x", pady=(2, 0))
            tk.Frame(d, bg=mau, width=14, height=4).pack(side="left", padx=(0, 6))
            self.xam(d, chu, wraplength=rong - 20).pack(side="left")

    def bang_dac_trung(self, cha, ds_k, b):
        xh, v = self.ket_qua["xh"], self.ket_qua["v"]
        q, mn, mx = xh["q"], xh["mn"], xh["mx"]
        bang = tk.Frame(cha, bg=VIEN)
        bang.pack(anchor="w")
        for c, s in enumerate(["Đặc trưng · công thức", "x (gốc)", "x′", "x′ trên thang 0 – 1", "TB CSDL"]):
            self.o_bang(bang, 0, c, s, font=F_DAM, bg=NEN, phai=c in (1, 2, 4))
        hang = 1
        for k in ds_k:
            tb = self.trung_binh[k]
            o = tk.Frame(bang, bg=THE, padx=8, pady=3)
            o.grid(row=hang, column=0, sticky="nsew", padx=(0, 1), pady=(0, 1))
            self.chu(o, f"X{k} · {self.tt[k]['ten_dac_trung']}", font=F_DAM).pack(fill="x")
            self.xam(o, CONG_THUC[k], wraplength=240).pack(fill="x")
            self.o_bang(bang, hang, 1, so_x(k, v[k]), font=("Segoe UI", 12, "bold"), phai=True)
            kep = " (kẹp)" if v[k] < mn[k] or v[k] > mx[k] else ""
            self.o_bang(bang, hang, 2, so(q[k]) + kep, phai=True)
            o = tk.Frame(bang, bg=THE, padx=8)
            o.grid(row=hang, column=3, sticky="nsew", padx=(0, 1), pady=(0, 1))
            self.thanh(o, q[k], (tb - mn[k]) / (mx[k] - mn[k]), MAU_BO[b]).pack(expand=True)
            self.o_bang(bang, hang, 4, so_x(k, tb), fg=XAM, phai=True)
            nghia = self.xam(bang, f"X{k} {'lớn' if v[k] > tb else 'nhỏ'} hơn trung bình nên {self.nghia(k, v[k])}.",
                             padx=8, pady=2)
            nghia.grid(row=hang + 1, column=0, columnspan=5, sticky="nsew", pady=(0, 1))
            hang += 2
        self.xam(cha, "Thanh: x′ của ảnh truy vấn trên thang [0; 1]; vạch đen: trung bình CSDL sau chuẩn hóa. "
                      "\"(kẹp)\": giá trị nằm ngoài [min; max] của CSDL nên x′ bị kẹp về 0 hoặc 1.", wraplength=600).pack(fill="x", pady=(6, 0))

    def the_bo(self, trong, b, tieu_de, hinh, chu_giai):
        ngoai, t = self.the(trong)
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        dau = tk.Frame(t, bg=THE)
        dau.pack(fill="x", pady=(0, 8))
        tk.Frame(dau, bg=MAU_BO[b], width=14, height=14).pack(side="left", padx=(0, 8))
        self.chu(dau, tieu_de, font=F_TIEU_DE, fg=MAU_BO[b]).pack(side="left")
        than = tk.Frame(t, bg=THE)
        than.pack(fill="x")
        trai = tk.Frame(than, bg=THE)
        trai.pack(side="left", anchor="n")
        tk.Label(trai, image=self.anh(hinh.crop(CAT_MAT), CO_MINH_HOA, "dac_trung"), bg=THE,
                 highlightthickness=1, highlightbackground=VIEN).pack(anchor="w")
        self.chu_giai(trai, chu_giai, CO_MINH_HOA)
        phai = tk.Frame(than, bg=THE)
        phai.pack(side="left", anchor="n", fill="x", expand=True, padx=(DEM, 0))
        return t, phai

    def ve_dac_trung(self):
        trong = self.trang["dac_trung"]["trong"]
        self.xoa(trong, "dac_trung")
        if self.ket_qua is None:
            ngoai, t = self.the(trong)
            ngoai.pack(fill="x", padx=DEM, pady=DEM)
            self.chu(t, "Chọn ảnh ở tab Tìm kiếm trước.", font=F_TIEU_DE, fg=XAM).pack(fill="x")
            return
        r = self.ket_qua
        kq, v = r["kq"], r["v"]
        self.cua_so.update_idletasks()
        rong = max(self.trang["dac_trung"]["canvas"].winfo_width(), 900) - 4 * DEM - 4

        ngoai, t = self.the(trong)
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        self.chu(t, f"39 đặc trưng của ảnh truy vấn  ·  {os.path.basename(r['tep_goc'])}", font=F_TIEU_DE).pack(fill="x")
        self.xam(t, "Vector = 5 hình học (X0 – X4) + 2 kết cấu (X5, X6) + 32 Color Histogram (X7 – X38), ghép đúng thứ tự "
                    "các cột của bảng dac_trung (trich_rut.TEN_COT). Mọi đặc trưng đo trên ảnh đã căn chỉnh, lọc nền.",
                 wraplength=rong).pack(fill="x")

        _, phai = self.the_bo(trong, "hinh_hoc", "Hình học · X0 – X4", ve_duong_do(kq["rgb"], kq["moc"]),
                              [(f"{ten}: {nghia}", mau) for ten, mau, nghia in DOAN_DO])
        self.bang_dac_trung(phai, range(5), "hinh_hoc")
        _, phai = self.the_bo(trong, "ket_cau", "Kết cấu · X5, X6", ve_vung(kq["rgb"], kq["moc"], ["cam", "long_may"]),
                              [VUNG["cam"], VUNG["long_may"]])
        self.bang_dac_trung(phai, [5, 6], "ket_cau")
        t, phai = self.the_bo(trong, "mau_sac", "Color Histogram · X7 – X38", ve_vung(kq["rgb"], kq["moc"], ["da"]),
                              [VUNG["da"]])
        rong_bd = rong - CO_MINH_HOA - DEM - 4
        cv = tk.Canvas(phai, width=rong_bd, height=280, bg=THE, highlightthickness=0)
        cv.pack(anchor="w")
        self.ve_histogram(cv, rong_bd, 280, v[7:], None, "")
        k_max = int(np.argmax(v[7:]))
        self.chu(phai, f"Bin lớn nhất: {o_mau(k_max)}  ({so(100 * v[7 + k_max], 1)}% điểm da)", font=F_DAM).pack(fill="x", pady=(6, 0))
        self.xam(phai, "h_k = n_k / N: tỉ lệ điểm da rơi vào bin k; tổng 32 cột = 100%. Đổi điểm da sang HSV, "
                       "H chia 8 ô trong 0° – 40° (mỗi ô 5°), S chia 4 ô (mỗi ô 0,25), bỏ kênh V để ít phụ thuộc ánh sáng.",
                 wraplength=rong_bd).pack(fill="x")
        self.chu(t, "32 giá trị gốc (% điểm da)  ·  X_k với k = 7 + 4 × (ô H) + (ô S)", font=F_DAM,
                 fg=MAU_BO["mau_sac"]).pack(fill="x", pady=(DEM, 4))
        luoi = tk.Frame(t, bg=VIEN)
        luoi.pack(anchor="w")
        self.o_bang(luoi, 0, 0, "", bg=NEN)
        for o_h in range(TR.SO_O_H):
            self.o_bang(luoi, 0, o_h + 1, f"H {o_h * 5}° – {o_h * 5 + 5}°" if o_h < TR.SO_O_H - 1 else "H 35° – 330°",
                        font=F_DAM, bg=NEN, phai=True)
        for o_s in range(TR.SO_O_S):
            self.o_bang(luoi, o_s + 1, 0, f"S {so(o_s * 0.25, 2)} – {so(o_s * 0.25 + 0.25, 2)}", font=F_DAM, bg=NEN)
            for o_h in range(TR.SO_O_H):
                k = 7 + o_h * TR.SO_O_S + o_s
                self.o_bang(luoi, o_s + 1, o_h + 1, f"X{k}  {so(100 * v[k], 1)}%", phai=True,
                            font=F_DAM if k == 7 + k_max else F_CHU, bg=NEN_TAB if k == 7 + k_max else THE)
        self.xam(t, "Ô tô vàng là bin lớn nhất.").pack(fill="x", pady=(4, 0))

        for chu in ("Ảnh trong CSDL lưu giá trị gốc ở bảng dac_trung (ảnh truy vấn tính lúc chạy, không ghi vào CSDL); "
                    "x′ = (x − min)/(max − min) dùng min, max của CSDL (min_max.json).",
                    nguon(TR.trich_vector, TK.chuan_hoa)):
            self.xam(trong, chu, bg=NEN, wraplength=rong).pack(fill="x", padx=DEM + 2, pady=(8, 0))
        tk.Frame(trong, bg=NEN, height=DEM).pack()

    def hang_cua(self, i):
        xh = self.ket_qua["xh"]
        return int((xh["S"][xh["con_lai"]] > xh["S"][i]).sum()) + 1

    def nghia(self, k, gia_tri):
        return MO_TA[k][1] if gia_tri > self.trung_binh[k] else MO_TA[k][0]

    def o_bang(self, cha, hang, cot, chu, font=F_CHU, fg=CHU, bg=THE, phai=False):
        o = tk.Label(cha, text=chu, font=font, fg=fg, bg=bg, anchor="e" if phai else "w", padx=8, pady=3)
        o.grid(row=hang, column=cot, sticky="nsew", padx=(0, 1), pady=(0, 1))
        return o

    def ve_histogram(self, cv, W, H, hq, hx, ma):
        trai, duoi, tren, phai = 56, 46, 30, 12
        vmax = max(float(hq.max()), float(hx.max()) if hx is not None else 0.0, 1e-9)
        gw = (W - trai - phai) / 32
        y0 = H - duoi
        cao = lambda g: y0 - (y0 - tren) * g / vmax
        for g in (0.0, vmax / 2, vmax):
            cv.create_line(trai, cao(g), W - phai, cao(g), fill=VIEN)
            cv.create_text(trai - 6, cao(g), text=f"{so(100 * g, 0)}%", anchor="e", font=F_XAM, fill=XAM)
        for k in range(32):
            x0 = trai + k * gw
            cv.create_rectangle(x0 + gw * 0.08, cao(hq[k]), x0 + gw * 0.92, y0, fill=mau_o(k), outline="#9CA3AF")
            if hx is not None:
                cv.create_rectangle(x0 + gw * 0.36, cao(hx[k]), x0 + gw * 0.64, y0, fill="#374151", outline="")
            elif hq[k] >= 0.02:
                cv.create_text(x0 + gw / 2, cao(hq[k]) - 2, text=so(100 * hq[k], 1), anchor="s", font=F_XAM, fill=CHU)
        for i in range(TR.SO_O_H):
            if i:
                cv.create_line(trai + i * 4 * gw, tren, trai + i * 4 * gw, y0 + 4, fill="#D1D5DB", dash=(2, 2))
            nhan = f"{i * 5}° – {i * 5 + 5}°" if i < TR.SO_O_H - 1 else "35° – 330°"
            cv.create_text(trai + (i * 4 + 2) * gw, y0 + 4, text=nhan, anchor="n", font=F_XAM, fill=XAM)
        cv.create_text(trai, H - 2, anchor="sw", font=F_XAM, fill=XAM,
                       text="Trục ngang: 8 ô H (ô đầu gồm cả H ≥ 330°); trong mỗi ô H, 4 cột là S tăng dần 0 → 1.")
        x = W - phai
        for mau, nhan, rong in ((("#374151", ma, 6),) if hx is not None else ()) + (("#E8B796", "truy vấn", 14),):
            t = cv.create_text(x, 8, text=nhan, anchor="ne", font=F_XAM, fill=CHU)
            x = cv.bbox(t)[0] - 6
            cv.create_rectangle(x - rong, 6, x, 18, fill=mau, outline="#9CA3AF" if rong == 14 else "")
            x -= rong + 16

    def ve_so_sanh(self):
        trong = self.trang["so_sanh"]["trong"]
        self.xoa(trong, "so_sanh")
        if self.ket_qua is None:
            ngoai, t = self.the(trong)
            ngoai.pack(fill="x", padx=DEM, pady=DEM)
            self.chu(t, "Chọn ảnh ở tab Tìm kiếm trước.", font=F_TIEU_DE, fg=XAM).pack(fill="x")
            return
        r = self.ket_qua
        xh, v = r["xh"], r["v"]
        i = xh["top"][self.chon]
        ma = xh["ds_ma"][i]
        q, x, xg = xh["q"], xh["Xn"][i], xh["X"][i]
        hang, so_xet = self.hang_cua(i), int(xh["con_lai"].sum())
        self.cua_so.update_idletasks()
        rong = max(self.trang["so_sanh"]["canvas"].winfo_width(), 900) - 4 * DEM - 4

        ngoai, t = self.the(trong)
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        self.chu(t, "Bấm vào một ảnh để so với ảnh truy vấn", font=F_TIEU_DE).pack(fill="x", pady=(0, 8))
        day = tk.Frame(t, bg=THE)
        day.pack(fill="x", pady=(0, 10))
        for h, j in enumerate(xh["top"]):
            nen = NEN_BEN if h == self.chon else NEN
            day.columnconfigure(h, weight=1, uniform="chon")
            o = tk.Frame(day, bg=nen, padx=8, pady=8, cursor="hand2")
            o.grid(row=0, column=h, sticky="nsew", padx=(0 if h == 0 else 8, 0))
            hinh = tk.Label(o, bg=nen, image=self.anh(CSDL.duong_dan_day_du(r["anh_top"][h]["duong_dan"]), 56, "so_sanh"))
            hinh.pack(side="left", padx=(0, 8))
            nhan = self.chu(o, f"#{h + 1}  {xh['ds_ma'][j]}\nS = {so(xh['S'][j])}", bg=nen,
                            font=F_DAM if h == self.chon else F_CHU)
            nhan.pack(side="left")
            for w in (o, hinh, nhan):
                w.bind("<Button-1>", lambda e, n=h: self.chon_so_sanh(n))
        hang_anh = tk.Frame(t, bg=THE)
        hang_anh.pack(fill="x", pady=(10, 0))
        for cot, h in enumerate([r["tep"], r["kq"]["rgb"],
                                 CSDL.duong_dan_day_du(r["anh_top"][self.chon]["duong_dan"]),
                                 os.path.join(XL.THU_MUC_DA_CAN_CHINH, ma + ".jpg")]):
            tk.Label(hang_anh, image=self.anh(h, 120, "so_sanh"), bg=THE).grid(row=0, column=cot, padx=(0 if cot == 0 else (24 if cot == 2 else 6), 0))
        tong_ket = tk.Frame(hang_anh, bg=THE)
        tong_ket.grid(row=0, column=4, rowspan=2, sticky="nw", padx=(40, 0))
        self.chu(tong_ket, f"Hạng {hang}", font=F_SO, fg=NHAN).pack(fill="x")
        self.chu(tong_ket, f"S = {so(xh['S'][i])}", font=F_SO).pack(fill="x", pady=(8, 0))

        ngoai, t = self.the(trong, "① Giá trị gốc")
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        bang = tk.Frame(t, bg=VIEN)
        bang.pack(anchor="w")
        for c, s in enumerate(["Bộ", "Ký hiệu", "Đặc trưng", "Truy vấn", ma, "TB CSDL"]):
            self.o_bang(bang, 0, c, s, font=F_DAM, bg=NEN, phai=3 <= c <= 5)
        for k in range(7):
            b = "hinh_hoc" if k < 5 else "ket_cau"
            for c, (s, f, mau, p) in enumerate([(TEN_BO[b], F_DAM, MAU_BO[b], False), (f"X{k}", F_CHU, CHU, False),
                                                (self.tt[k]["ten_dac_trung"], F_CHU, CHU, False),
                                                (so_x(k, v[k]), F_DAM, CHU, True), (so_x(k, xg[k]), F_DAM, CHU, True),
                                                (so_x(k, self.trung_binh[k]), F_CHU, XAM, True)]):
                self.o_bang(bang, k + 1, c, s, font=f, fg=mau, phai=p)

        ngoai, t = self.the(trong, "② Khoảng cách từng bộ")
        ngoai.pack(fill="x", padx=DEM, pady=(DEM, 0))
        self.chu(t, "D_b = √Σ(q′ − x′)² / √n_b", font=("Segoe UI", 12, "bold")).pack(fill="x")
        self.xam(t, "Khoảng cách Euclid trong từng bộ, chia √(số chiều n_b) để cả ba bộ cùng nằm trong [0; 1]: "
                    "bộ 32 chiều không lấn át bộ 2 chiều.", wraplength=rong).pack(fill="x", pady=(0, 4))
        for b, vt in TR.BO.items():
            n = vt.stop - vt.start
            bp = (q[vt] - x[vt]) ** 2
            tong = float(bp.sum())
            d = xh["d_bo"][b][i]
            dau = tk.Frame(t, bg=THE)
            dau.pack(fill="x", pady=(10, 0))
            tk.Frame(dau, bg=MAU_BO[b], width=12, height=12).pack(side="left", padx=(0, 6))
            self.chu(dau, f"{TEN_BO[b]}  ({n} chiều, X{vt.start} – X{vt.stop - 1})", font=F_DAM, fg=MAU_BO[b]).pack(side="left")
            trong_can = " + ".join(so(s, 5) for s in bp) if n <= 7 else f"tổng {n} bình phương"
            self.chu(t, f"{KY_HIEU_BO[b]} = √({trong_can}) / √{n} = √{so(tong, 5)} / {so(np.sqrt(n))} = "
                        f"{so(np.sqrt(tong))} / {so(np.sqrt(n))} = {so(d)}", wraplength=rong).pack(fill="x")

        ngoai, t = self.the(trong, "③ Gộp và xếp hạng")
        ngoai.pack(fill="x", padx=DEM, pady=DEM)
        dh = [xh["d_bo"][b][i] for b in TR.BO]
        self.chu(t, f"D = 1/3·D_hh + 1/3·D_kc + 1/3·D_ms = ({' + '.join(so(s) for s in dh)}) / 3 = {so(xh['D'][i])}",
                 font=("Segoe UI", 12, "bold")).pack(fill="x")
        self.xam(t, "Trọng số cố định 1/3 cho mỗi bộ (tim_kiem.TRONG_SO, Báo cáo 2 Phần 4 mục 1.3).").pack(fill="x")
        self.chu(t, f"S = 1/(1 + D) = 1/(1 + {so(xh['D'][i])}) = {so(xh['S'][i])}", font=F_SO).pack(fill="x", pady=(8, 0))
        self.xam(t, "D = 0 thì S = 1 (hai vector trùng nhau); D càng lớn thì S càng nhỏ.").pack(fill="x")
        self.chu(t, f"→ hạng {hang} / {so_xet}", font=F_SO, fg=NHAN).pack(fill="x", pady=(8, 0))
        self.xam(t, f"Tính S cho cả {so_xet} ảnh rồi sắp giảm dần; S bằng nhau thì giữ thứ tự mã ảnh.").pack(fill="x")
        bang = tk.Frame(t, bg=VIEN)
        bang.pack(anchor="w", pady=(8, 0))
        for c, s in enumerate(["Hạng", "Mã ảnh", "D", "S"]):
            self.o_bang(bang, 0, c, s, font=F_DAM, bg=NEN, phai=c >= 2)
        for h, j in enumerate(xh["top"]):
            nen = NEN_TAB if j == i else THE
            for c, s in enumerate([f"#{h + 1}", xh["ds_ma"][j] + ("  ← ảnh đang so" if j == i else ""),
                                   so(xh["D"][j]), so(xh["S"][j])]):
                self.o_bang(bang, h + 1, c, s, font=F_DAM if j == i else F_CHU, bg=nen, phai=c >= 2)
        self.chu(t, ("Nghĩa là: S lớn nhất nên đứng đầu" if hang == 1 else
                     f"Nghĩa là: có {hang - 1} ảnh có S lớn hơn nên đứng hạng {hang}")
                 + "; S chỉ dùng để xếp hạng, không phải phần trăm giống nhau.", font=F_DAM).pack(fill="x", pady=(8, 0))

    def chon_so_sanh(self, j):
        self.chon = j
        self.cua_so.after_idle(self.ve_so_sanh)


if __name__ == "__main__":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    cua_so = tk.Tk()
    UngDung(cua_so)
    cua_so.mainloop()
