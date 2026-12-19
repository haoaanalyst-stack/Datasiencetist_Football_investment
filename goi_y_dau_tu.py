"""GỢI Ý CLB ĐỂ ĐẦU TƯ THEO SỐ NĂM BẠN MUỐN NẮM GIỮ

Cách chạy:
    python goi_y_dau_tu.py        (máy sẽ hỏi số năm)
    python goi_y_dau_tu.py 3      (đầu tư 3 năm)

Kết quả in ra màn hình và lưu vào outputs/goi_y_dau_tu_<số năm>_nam.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "model"))

import pandas as pd  # noqa: E402

from config import OUTPUTS, PILLARS, SCORE_SEASON  # noqa: E402  (config cũng bật in tiếng Việt)
from features import build_panel_full  # noqa: E402
from horizon import (GROUP_NAMES, MAX_HORIZON, evaluate, fit_and_predict, group_history,  # noqa: E402
                     prepare, safe_check)

TOP_N = 10
TIERS = [(300e6, "Lớn (>300 tr€)"), (100e6, "Trung (100-300 tr€)"),
         (30e6, "Nhỏ (30-100 tr€)"), (0, "Rất nhỏ (<30 tr€)")]


def ask_years() -> int:
    raw = sys.argv[1] if len(sys.argv) > 1 else input(
        f"Bạn muốn đầu tư trong bao nhiêu năm? (1-{MAX_HORIZON}): ")
    try:
        h = int(str(raw).strip())
    except ValueError:
        sys.exit(f"'{raw}' không phải số năm hợp lệ. Hãy nhập một số nguyên từ 1 đến {MAX_HORIZON}.")
    if not 1 <= h <= MAX_HORIZON:
        sys.exit(f"Dữ liệu chỉ đủ để dự báo và kiểm chứng tối đa {MAX_HORIZON} năm "
                 f"(Transfermarkt dừng ở mùa 2025/26). Hãy chọn từ 1 đến {MAX_HORIZON}.")
    return h


def tier(v):
    return next(name for lo, name in TIERS if v >= lo) if pd.notna(v) else "Không rõ"


def pct(x):
    return f"{x:+.0f}%"


def strongest(row) -> str:
    s = pd.Series({PILLARS[p]["ten"].split(" (")[0]: row[p] for p in PILLARS}).sort_values(ascending=False)
    return ", ".join(s.index[:2])


def main():
    h = ask_years()
    print(f"\nĐang phân tích cho kỳ hạn {h} năm (mất khoảng 1-2 phút)...")
    panel, sv = build_panel_full()
    d = prepare(panel, sv, h)
    ev, oos = evaluate(d, h)
    hist = group_history(oos)
    now, info = fit_and_predict(d, h)
    now["phan_khuc"] = now.squad_value.map(tier)
    now["gia_tri_tr_eur"] = (now.squad_value / 1e6).round(0)
    now = now.sort_values("du_bao_trung_binh", ascending=False)
    now["hang"] = range(1, len(now) + 1)

    print("\n" + "=" * 80)
    print(f" ĐẦU TƯ {h} NĂM: GỢI Ý CLB (dữ liệu mùa {SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}, {len(now)} CLB)")
    print("=" * 80)

    # ----- Yếu tố quan trọng với kỳ hạn này -----
    coef = pd.Series(info["he_so"]["trung_binh"])
    share = (coef.clip(lower=0) / coef.clip(lower=0).sum() * 100).sort_values(ascending=False)
    print(f"\nMô hình học từ {info['so_quan_sat']:,} trường hợp CLB x mùa ({info['mua_hoc'][0]}-{info['mua_hoc'][1]}).")
    print(f"Với kỳ hạn {h} năm, mức ảnh hưởng của từng yếu tố:")
    for k, v in share.items():
        if v >= 1:
            print(f"  - {PILLARS[k]['ten']:<40s} {v:4.0f}%")
    for k in coef[coef < -0.02].index:
        print(f"  - {PILLARS[k]['ten']:<40s} ngược chiều: điểm cao lại đi kèm tăng giá chậm hơn")

    # ----- Danh sách -----
    def show(df, title):
        print(f"\n{title}")
        print(f"  {'#':>3}  {'CLB':<27s}{'Giải':<27s}{'Giá trị':>8s}  Điểm mạnh nhất")
        for _, r in df.iterrows():
            print(f"  {r.hang:>3}  {r.club_name[:26]:<27s}{str(r.league_name)[:26]:<27s}"
                  f"{r.gia_tri_tr_eur:>6.0f}tr  {strongest(r)}")

    show(now.head(TOP_N), f"1) PHÙ HỢP NHẤT (tăng trưởng kỳ vọng cao nhất), top {TOP_N}:")
    grp_a = now[now.nhom == GROUP_NAMES[0]]
    show(grp_a.sort_values("du_bao_xau", ascending=False).head(5),
         "2) AN TOÀN NHẤT trong nhóm A (kịch bản xấu nhẹ nhất):")
    print("\n3) TỐT NHẤT THEO TỪNG MỨC VỐN (giá trị đội hình hiện tại):")
    for _, name in TIERS:
        sub = now[now.phan_khuc == name].head(3)
        print(f"  - {name:<22s}: " + ", ".join(f"{r.club_name} (hạng {r.hang})" for _, r in sub.iterrows()))

    # ----- Lịch sử theo nhóm (hiệu chỉnh) -----
    print(f"\n4) TRONG QUÁ KHỨ, CLB Ở TỪNG NHÓM HẠNG THỰC TẾ RA SAO SAU {h} NĂM?")
    print("   (thử lại mô hình trên các mùa cũ, chỉ dùng dữ liệu có trước mỗi mùa)")
    print(f"   {'Nhóm':<14s}{'Số ca':>7s}{'Xấu 10%':>10s}{'Trung vị':>10s}{'Tốt 90%':>10s}"
          f"{'% tăng giá':>12s}{'% mất ≥50%':>12s}")
    for g, r in hist.iterrows():
        print(f"   {g:<14s}{r.so_truong_hop:>7.0f}{pct(r.xau_10pct):>10s}{pct(r.trung_vi):>10s}"
              f"{pct(r.tot_90pct):>10s}{r.ty_le_tang_gia:>11.0f}%{r.ty_le_mat_nua_gia_tri:>11.0f}%")
    sc = safe_check(oos)
    print(f"   Danh sách AN TOÀN trong nhóm A: kịch bản xấu {pct(sc['an_toan_xau'])} (phần còn lại "
          f"{pct(sc['con_lai_xau'])}); trung vị {pct(sc['an_toan_tv'])} (phần còn lại {pct(sc['con_lai_tv'])}).")
    if sc["an_toan_xau"] <= sc["con_lai_xau"]:
        print(f"   ! Với kỳ hạn {h} năm, danh sách AN TOÀN trong quá khứ KHÔNG an toàn hơn: chỉ nên tham khảo.")

    print("\nĐỘ TIN CẬY VÀ LƯU Ý:")
    print(f"  - Đã thử lại trên {len(ev)} mùa ({ev.mua_kiem_tra.min()}-{ev.mua_kiem_tra.max()}). "
          f"Tương quan thứ hạng dự báo với thực tế: {ev.spearman_mo_hinh.mean():.2f} (0 = đoán mò, 1 = hoàn hảo).")
    if len(ev) < 3:
        print(f"  ! Chỉ có {len(ev)} mùa để thử lại: kết quả cho kỳ hạn {h} năm kém chắc chắn.")
    print("  - Mô hình mạnh nhất ở việc TRÁNH CLB tồi (nhóm D); khác biệt giữa các CLB trong nhóm A nhỏ.")
    print("  - Đo bằng GIÁ TRỊ ĐỘI HÌNH (Transfermarkt), chưa tính giá mua cổ phần, nợ, lương.")
    print("  - CLB xuống hạng bị tụt giá trị một phần do mất dữ liệu cầu thủ, nên mức lỗ nhóm D hơi phóng đại.")
    print("  - Chỉ dùng cho học tập, không phải khuyến nghị đầu tư.")

    out = now[["hang", "club_name", "league_name", "phan_khuc", "gia_tri_tr_eur", "nhom",
               "diem_phu_hop"]].copy()
    hist_map = hist.rename(columns=lambda c: f"lich_su_nhom_{c}")
    out = out.merge(hist_map, left_on="nhom", right_index=True, how="left")
    for p in PILLARS:
        out[f"{p} ({PILLARS[p]['ten']})"] = now[p] * 100     # prepare() đã chia 100 để học
    out = out.round(1)
    OUTPUTS.mkdir(exist_ok=True)
    path = OUTPUTS / f"goi_y_dau_tu_{h}_nam.csv"
    out.to_csv(path, index=False, encoding="utf-8-sig")
    ev.to_csv(OUTPUTS / f"kiem_chung_ky_han_{h}_nam.csv", index=False, encoding="utf-8-sig")
    print(f"\nĐã lưu bảng đầy đủ {len(out)} CLB: {path.relative_to(path.parents[1])}")


if __name__ == "__main__":
    main()
