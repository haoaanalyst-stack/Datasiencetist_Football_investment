"""Bước 2.5: SÀNG LỌC CHỈ SỐ - chỉ giữ chỉ số thật sự giúp dự báo.

Với MỖI chỉ số (cũ + mới), đo:
  1. Khả năng dự báo (IC = tương quan thứ hạng Spearman giữa chỉ số mùa s và mức tăng giá trị
     đội hình sau h mùa), tính riêng từng mùa rồi lấy trung bình. Đổi dấu theo hướng giả thuyết,
     nên IC dương = chỉ số đúng hướng như ta nghĩ.
  2. Độ ổn định: % số mùa IC cùng dấu với trung bình.
  3. Trùng lặp: cặp chỉ số tương quan > 0,85 với nhau -> chỉ giữ 1.

CHỐNG TỰ LỪA MÌNH: quyết định giữ/bỏ chỉ dựa trên GIAI ĐOẠN HỌC (mùa 2013-2018).
Giai đoạn THỬ (2019-2023) chỉ để xem kết luận có còn đúng không. Nếu chọn chỉ số bằng chính
dữ liệu dùng để kiểm chứng, kết quả kiểm chứng sẽ đẹp giả.

Chạy: python model/sang_loc.py   -> outputs/sang_loc_chi_so.csv
"""
import warnings

import numpy as np
import pandas as pd

from config import OUTPUTS, PILLARS_V1, PROCESSED
from features import build_panel_full, future_value_growth

TRAIN = (2013, 2018)
TEST = (2019, 2023)
HORIZONS = (1, 2, 3)

# Chỉ số mới: (hướng giả thuyết, trụ cột dự kiến). 0 = chưa biết hướng, để dữ liệu quyết định.
NEW = {
    "elo": (+1, "P1_thanh_tich"), "elo_change_1y": (+1, "P1_thanh_tich"),
    "top_scorer_goal_share": (-1, "lop_rui_ro"), "u23_minutes_share": (+1, "P2_doi_hinh"),
    "minutes_continuity": (+1, "P6_dieu_hanh"),
    "league_balance": (0, "P3_giai_dau"), "league_champions_5y": (0, "P3_giai_dau"),
    "fx_volatility_3y": (-1, "lop_rui_ro"), "fx_change_3y": (+1, "lop_rui_ro"),
    "wiki_log_views_en": (+1, "P7_thuong_hieu"), "wiki_views_growth": (+1, "P7_thuong_hieu"),
    "wiki_log_views_vi": (+1, "P7_thuong_hieu"),
}


def ic_by_season(d, col, target):
    x = d[[col, target, "season"]].dropna()
    return x.groupby("season").apply(lambda g: g[col].corr(g[target], method="spearman")
                                     if len(g) > 30 else np.nan, include_groups=False)


def main():
    warnings.filterwarnings("ignore", message="An input array is constant")
    p, sv = build_panel_full()
    p.to_csv(PROCESSED / "club_season_panel_v2.csv", index=False, encoding="utf-8-sig")
    # Ứng viên = bộ chỉ số GỐC (bản 1) + chỉ số mới -> chạy lại luôn ra cùng kết quả
    old = {i: (d, k) for k, v in PILLARS_V1.items() for i, d in v["chi_so"].items()}
    cands = {**old, **{k: v for k, v in NEW.items() if k in p.columns}}

    rows = []
    for h in HORIZONS:
        p[f"t{h}"] = future_value_growth(p, sv, h)
    for c, (direction, pillar) in cands.items():
        r = {"chi_so": c, "tru_cot": pillar, "moi": c in NEW, "huong_gia_thuyet": direction,
             "trong_pct": round(p[c].isna().mean() * 100)}
        sign = direction if direction != 0 else 1
        for h in HORIZONS:
            ic = ic_by_season(p, c, f"t{h}") * sign
            tr, te = ic[ic.index.to_series().between(*TRAIN)], ic[ic.index.to_series().between(*TEST)]
            r[f"IC_hoc_h{h}"], r[f"IC_thu_h{h}"] = tr.mean(), te.mean()
            if h == 2:
                r["on_dinh_hoc_pct"] = (np.sign(tr) == np.sign(tr.mean())).mean() * 100
                r["so_mua_hoc"] = tr.notna().sum()
        rows.append(r)
    t = pd.DataFrame(rows)
    t["IC_hoc_TB"] = t[[f"IC_hoc_h{h}" for h in HORIZONS]].mean(axis=1)
    t["IC_thu_TB"] = t[[f"IC_thu_h{h}" for h in HORIZONS]].mean(axis=1)
    # Hướng chưa biết: lấy hướng theo giai đoạn học
    unk = t.huong_gia_thuyet == 0
    t.loc[unk, "huong_theo_du_lieu"] = np.sign(t.loc[unk, "IC_hoc_TB"])

    # Trùng lặp (trên giai đoạn học)
    cols = t.chi_so.tolist()
    corr = p[p.season.between(*TRAIN)][cols].corr(method="spearman").abs()
    dup = []
    for c in cols:
        others = corr[c].drop(c)
        dup.append(", ".join(f"{o} ({v:.2f})" for o, v in others[others > 0.85].items()))
    t["trung_voi"] = dup

    def verdict(r):
        ic = abs(r.IC_hoc_TB) if r.huong_gia_thuyet == 0 else r.IC_hoc_TB
        if r.so_mua_hoc < 3:
            return "chưa đủ mùa để kết luận"
        if ic >= 0.05 and r.on_dinh_hoc_pct >= 60:
            return "GIỮ"
        if ic <= -0.05:
            return "NGƯỢC HƯỚNG - xem lại"
        return "BỎ (yếu)"
    t["de_xuat"] = t.apply(verdict, axis=1)
    t = t.sort_values(["tru_cot", "IC_hoc_TB"], ascending=[True, False])
    out = OUTPUTS / "sang_loc_chi_so.csv"
    t.round(3).to_csv(out, index=False, encoding="utf-8-sig")
    show = ["chi_so", "tru_cot", "moi", "huong_gia_thuyet", "trong_pct", "IC_hoc_TB", "IC_thu_TB",
            "on_dinh_hoc_pct", "so_mua_hoc", "de_xuat", "trung_voi"]
    with pd.option_context("display.width", 250, "display.max_colwidth", 40):
        print(t[show].round(3).to_string(index=False))
    print(f"\n-> {out.name}")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
