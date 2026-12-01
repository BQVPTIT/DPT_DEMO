import os
import csv
import shutil
import numpy as np
import cv2
import dlib

import xu_ly_anh as XL

NGUONG_NET = 20.0

NGUONG_MAT_YEU = -1.0

HE_SO_KEO = 1.25
NGUONG_LECH_MOC = 0.08

COT_NHAT_KY = ["dat", "ly_do", "do_net", "so_mat", "diem_mat", "lech_moc", "ti_le_khung", "lech_tam",
           "goc_nghieng", "he_so", "ti_le_mat", "thieu"]

_bo_do_mat = None
_bo_do_diem_moc = None


def danh_so_anh(thu_muc_nguon):
    os.makedirs(XL.THU_MUC_ANH_GOC, exist_ok=True)
    ds_tep = sorted((f for f in os.listdir(thu_muc_nguon) if f.lower().endswith(".jpg")), key=str.lower)
    with open(os.path.join(XL.THU_MUC_GOC, "data", "ten_goc.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["ma_anh", "ten_goc"])
        for i, ten_tep in enumerate(ds_tep, start=1):
            ma = f"man_{i:04d}"
            shutil.copyfile(os.path.join(thu_muc_nguon, ten_tep), os.path.join(XL.THU_MUC_ANH_GOC, ma + ".jpg"))
            w.writerow([ma, ten_tep])
    return len(ds_tep)


def thu_nho_khoi(anh, k):
    if k <= 1:
        return anh.astype(np.float64)
    h, w = anh.shape[0] // k * k, anh.shape[1] // k * k
    return anh[:h, :w].astype(np.float64).reshape(h // k, k, w // k, k, -1).mean(axis=(1, 3))


def lam_vuong(tep, tep_ra):
    if not la_jpg(tep):
        return False, "khong phai JPG"
    rgb = doc_rgb(tep)
    if rgb is None or rgb.ndim != 3:
        return False, "khong doc duoc"
    h, w = rgb.shape[:2]
    k_do = max(1, int(np.ceil(max(h, w) / 640)))
    nho = thu_nho_khoi(rgb, k_do)
    so_mat, khung, _, _ = tim_diem_moc(np.round(XL.chuyen_xam(nho)).astype(np.uint8))
    if so_mat != 1:
        return False, "so khuon mat khac 1"
    l, t, r, b = [x * k_do for x in khung]
    a = int(min(2 * max(r - l, b - t), h, w))
    x0 = int(np.clip(round((l + r) / 2 - a / 2), 0, w - a))
    y0 = int(np.clip(round((t + b) / 2 - a / 2), 0, h - a))
    vuong = thu_nho_khoi(rgb[y0:y0 + a, x0:x0 + a], max(1, a // XL.CANH_ANH))
    n = vuong.shape[0]
    toa_do = np.minimum((np.arange(XL.CANH_ANH) + 0.5) * n / XL.CANH_ANH - 0.5, n - 1.001).clip(0)
    ys, xs = np.meshgrid(toa_do, toa_do, indexing="ij")
    ra = np.clip(np.round(XL.noi_suy_song_tuyen(vuong, xs, ys)), 0, 255).astype(np.uint8)
    ok, bo_dem = cv2.imencode(".jpg", ra[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    bo_dem.tofile(tep_ra)
    return True, ""


def la_jpg(tep):
    try:
        with open(tep, "rb") as f:
            return f.read(3) == b"\xff\xd8\xff"
    except OSError:
        return False


def doc_rgb(tep):
    try:
        du_lieu = np.fromfile(tep, dtype=np.uint8)
        bgr = cv2.imdecode(du_lieu, cv2.IMREAD_UNCHANGED)
    except Exception:
        return None
    if bgr is None:
        return None
    if bgr.ndim != 3 or bgr.shape[2] != 3:
        return bgr
    return bgr[:, :, ::-1].copy()


def tim_diem_moc(xam_u8):
    global _bo_do_mat, _bo_do_diem_moc
    if _bo_do_mat is None:
        _bo_do_mat = dlib.get_frontal_face_detector()
        _bo_do_diem_moc = dlib.shape_predictor(XL.TEP_MO_HINH)
    khung, diem, _ = _bo_do_mat.run(xam_u8, 1, NGUONG_MAT_YEU)
    manh = [i for i, d in enumerate(diem) if d >= 0]
    if len(manh) >= 2 or len(khung) == 0:
        return len(manh), None, None, None
    i = manh[0] if manh else int(np.argmax(diem))
    r = khung[i]
    hinh_moc = _bo_do_diem_moc(xam_u8, r)
    moc = np.array([[hinh_moc.part(k).x, hinh_moc.part(k).y] for k in range(68)], dtype=np.float64)
    return 1, (r.left(), r.top(), r.right(), r.bottom()), moc, float(diem[i])


def lech_diem_moc(xam, moc):
    cao = int(round(XL.CANH_ANH * HE_SO_KEO))
    ys, xs = np.mgrid[0:cao, 0:XL.CANH_ANH].astype(np.float64)
    keo = XL.noi_suy_song_tuyen(xam, xs, np.minimum(ys / HE_SO_KEO, XL.CANH_ANH - 1.001))
    so_mat, _, q, _ = tim_diem_moc(np.round(keo).astype(np.uint8))
    if so_mat != 1:
        return 1.0
    q[:, 1] /= HE_SO_KEO
    d_mat = XL.khoang_cach_diem(*XL.tam_hai_mat(moc))
    return float(np.mean(np.sqrt(((moc - q) ** 2).sum(axis=1))) / d_mat)


def mat_na_khuon_mat(moc):
    trai, phai = XL.tam_hai_mat(moc)
    d_mat = XL.khoang_cach_diem(trai, phai)
    tran = moc[26:16:-1].copy()
    tran[:, 1] -= 0.6 * d_mat
    return XL.mat_na_da_giac(np.vstack([moc[0:17], tran]))


def xu_ly_mot_anh(tep, giu_trung_gian=False):
    kq = {"dat": False, "ly_do": ""}
    kq.update({c: "" for c in COT_NHAT_KY[2:]})

    if not la_jpg(tep):
        kq["ly_do"] = "khong phai JPG"
        return kq
    rgb = doc_rgb(tep)
    if rgb is None:
        kq["ly_do"] = "khong doc duoc"
        return kq
    if rgb.shape != (XL.CANH_ANH, XL.CANH_ANH, 3):
        kq["ly_do"] = "sai kich thuoc/so kenh"
        return kq

    xam = XL.chuyen_xam(rgb)

    kq["do_net"] = XL.phuong_sai_laplace(xam)
    if kq["do_net"] < NGUONG_NET:
        kq["ly_do"] = "anh mo"
        return kq

    so_mat, khung, moc, diem = tim_diem_moc(np.round(xam).astype(np.uint8))
    kq["so_mat"] = so_mat
    if so_mat != 1:
        kq["ly_do"] = "so khuon mat khac 1"
        return kq
    l, t, r, b = khung
    kq["diem_mat"] = diem
    kq["lech_moc"] = lech_diem_moc(xam, moc)
    if kq["lech_moc"] >= NGUONG_LECH_MOC:
        kq["ly_do"] = "diem moc khong on dinh"
        return kq
    kq["ti_le_khung"] = (r - l) * (b - t) / float(XL.CANH_ANH * XL.CANH_ANH)
    kq["lech_tam"] = XL.khoang_cach_diem(((l + r) / 2.0, (t + b) / 2.0), (XL.TAM_ANH, XL.TAM_ANH))

    rgb_tho, xam_tho = rgb, xam
    trai, phai = XL.tam_hai_mat(moc)
    theta = np.arctan2(phai[1] - trai[1], phai[0] - trai[0])
    s = XL.D_MAT / XL.khoang_cach_diem(trai, phai)
    m = (trai + phai) / 2.0
    kq["goc_nghieng"] = float(np.degrees(theta))
    kq["he_so"] = s
    co_du_lieu = XL.can_chinh_anh(np.ones((XL.CANH_ANH, XL.CANH_ANH)), theta, s, m, nen=0.0) > 0.5
    rgb = np.clip(np.round(XL.can_chinh_anh(rgb, theta, s, m)), 0, 255).astype(np.uint8)
    moc_tho = moc
    moc = np.round(XL.can_chinh_diem(moc, theta, s, m), 3)
    xam = np.round(XL.chuyen_xam(rgb)).astype(np.uint8)

    mat = mat_na_khuon_mat(moc)
    kq["ti_le_mat"] = float(mat.mean())
    kq["thieu"] = float((mat & ~co_du_lieu).sum() / max(mat.sum(), 1))
    if giu_trung_gian:
        kq["trung_gian"] = dict(rgb_tho=rgb_tho, xam_tho=xam_tho, khung=khung,
                                moc_tho=moc_tho, rgb_can_chinh=rgb.copy(), mat_na=mat & co_du_lieu)
    rgb[~(mat & co_du_lieu)] = 255

    kq.update(dat=True, rgb=rgb, xam=xam, moc=moc)
    return kq


def chay():
    shutil.rmtree(XL.THU_MUC_TIEN_XU_LY, ignore_errors=True)
    os.makedirs(XL.THU_MUC_DA_CAN_CHINH)
    ds_tep = sorted(f for f in os.listdir(XL.THU_MUC_ANH_GOC) if f.lower().endswith(".jpg"))
    so_dat = 0
    with open(XL.TEP_DIEM_MOC, "w", newline="") as f_moc, open(XL.TEP_NHAT_KY, "w", newline="") as f_nk:
        ghi_moc, ghi_nk = csv.writer(f_moc), csv.writer(f_nk)
        ghi_moc.writerow(["ma_anh"] + [f"{c}{i}" for i in range(68) for c in "xy"])
        ghi_nk.writerow(["ma_anh"] + COT_NHAT_KY)
        for ten_tep in ds_tep:
            ma = os.path.splitext(ten_tep)[0]
            kq = xu_ly_mot_anh(os.path.join(XL.THU_MUC_ANH_GOC, ten_tep))
            ghi_nk.writerow([ma] + [int(kq[c]) if c == "dat" else kq[c] for c in COT_NHAT_KY])
            if not kq["dat"]:
                continue
            so_dat += 1
            cv2.imwrite(os.path.join(XL.THU_MUC_DA_CAN_CHINH, ma + ".jpg"), kq["rgb"][:, :, ::-1])
            ghi_moc.writerow([ma] + [f"{v:.3f}" for v in kq["moc"].ravel()])
    print(f"Tien xu ly xong: {so_dat}/{len(ds_tep)} anh dat.")
    return so_dat


if __name__ == "__main__":
    chay()
