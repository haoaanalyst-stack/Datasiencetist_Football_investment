"""Bước 4.1: BỘ DỮ LIỆU HỌC cho lớp Tiềm năng.

Mỗi dòng = 1 CLB x 1 mùa s x 1 kỳ hạn h (1-5 năm):
  đầu vào  = điểm 6 trụ cột (P1..P6) và điểm từng chỉ số (s_...) ở mùa s, thang 0-100
  kết quả  = log(giá trị đội hình mùa s+h / mùa s)

VẤN ĐỀ: khi CLB rớt khỏi giải hạng nhất, dữ liệu thường chỉ còn định giá vài cầu thủ. Tổng giá trị vì vậy
"sụp" một phần do THIẾU DỮ LIỆU chứ không phải do đội hình mất giá.

Hai cột kết quả:
  tang_tho  so thẳng: tổng (tối đa 25 người) lúc sau / lúc đầu. Phóng đại mức lỗ khi thiếu dữ liệu.
  tang_sua  so CÙNG SỐ NGƯỜI: nếu CLB đã rớt hạng và lúc sau chỉ còn k < 16 cầu thủ được định giá
            thì so với k cầu thủ đắt nhất lúc đầu. Các dòng khác giữ nguyên như tang_tho.
Bạn chốt 19/12/2026: dùng tang_sua làm mục tiêu học (TARGET); tang_tho giữ lại để đối chiếu.
CLB biến mất khỏi dữ liệu (mat_tich = 1) không có kết quả: thường là trường hợp xấu (vd. phá sản).

KHÔNG NHÌN TRƯỚC: khi dự báo mùa t chỉ được học các dòng có mua_ket_qua <= t.

Chạy: python model/bo_du_lieu_hoc.py -> data/processed/bang_hoc_ky_han.csv, outputs/bang_hoc_tom_tat.csv
"""
import numpy as np
import pandas as pd

import features
from config import OUTPUTS, PILLARS, PROCESSED, SCORE_SEASON, WEIGHTS
from features import build_panel_full, load_raw, squad_values
from scoring import score

FIRST_TRAIN_SEASON = 2013     # mùa đầu tiên có đủ chỉ số (giống horizon.py)
HORIZONS = range(1, 6)
TARGET = "tang_sua"           # mục tiêu học chính thức của lớp Tiềm năng (bước 4.2 trở đi)
MIN_PLAYERS = 16              # dưới mức này (và đã rớt hạng) coi là thiếu dữ liệu đội hình


def top_k_values(seasons) -> pd.Series:
    """Tổng giá trị k cầu thủ đắt nhất (k = 1..15) của mỗi CLB mỗi mùa, dùng lại đúng hàm squad_values."""
    _, _, _, players, valuations, transfers = load_raw()
    goc, parts = features.SQUAD_SIZE, []
    try:
        for k in range(1, MIN_PLAYERS):
            features.SQUAD_SIZE = k
            parts.append(squad_values(valuations, players, seasons, transfers)
                         [["club_id", "season", "squad_value"]].assign(k=k))
    finally:
        features.SQUAD_SIZE = goc
    return pd.concat(parts).set_index(["club_id", "season", "k"]).squad_value


def learning_table(panel: pd.DataFrame, sv: pd.DataFrame, topk: pd.Series) -> pd.DataFrame:
    s = score(panel, WEIGHTS)
    hang_nhat = set(zip(panel.club_id, panel.season))
    inds = [f"s_{i}" for p in PILLARS.values() for i in p["chi_so"]]
    parts = []
    for h in HORIZONS:
        sau = sv[["club_id", "season", "squad_value", "n_valued_players"]].rename(
            columns={"squad_value": "gia_tri_sau", "n_valued_players": "so_cau_thu_sau"})
        sau["season"] -= h
        d = s[s.season.between(FIRST_TRAIN_SEASON, SCORE_SEASON - h) & s.squad_value.notna()]
        d = d.merge(sau, on=["club_id", "season"], how="left")
        d["ky_han"], d["mua_ket_qua"] = h, d.season + h
        d["con_hang_nhat"] = [int((c, t) in hang_nhat) for c, t in zip(d.club_id, d.mua_ket_qua)]
        d["mat_tich"] = d.gia_tri_sau.isna().astype(int)
        d["thieu_du_lieu_sau"] = ((d.con_hang_nhat == 0) & (d.so_cau_thu_sau < MIN_PLAYERS)).astype(int)
        d["tang_tho"] = np.log(d.gia_tri_sau / d.squad_value)
        d["tang_sua"] = d.tang_tho
        low = d.thieu_du_lieu_sau == 1
        k = d.loc[low, ["so_cau_thu_sau", "n_valued_players"]].min(axis=1).astype(int)
        dau = topk.reindex(list(zip(d.club_id[low], d.season[low], k))).values
        d.loc[low, "tang_sua"] = np.log(d.gia_tri_sau[low] / dau)
        parts.append(d)
    out = pd.concat(parts, ignore_index=True)
    return out[["club_id", "club_name", "league_name", "season", "ky_han", "mua_ket_qua", "squad_value",
                "gia_tri_sau", "so_cau_thu_sau", "con_hang_nhat", "thieu_du_lieu_sau", "mat_tich",
                "tang_tho", "tang_sua", "FIPS"] + list(PILLARS) + inds]


def check(t: pd.DataFrame, panel: pd.DataFrame):
    """Kiểm tra bảng học trước khi dùng."""
    assert not t.duplicated(["club_id", "season", "ky_han"]).any(), "trùng dòng"
    assert (t.mua_ket_qua == t.season + t.ky_han).all() and t.mua_ket_qua.max() <= SCORE_SEASON
    ok = t.mat_tich == 0
    assert np.isfinite(t.loc[ok, ["tang_tho", "tang_sua"]]).all().all(), "kết quả vô hạn / trống"
    same = ok & (t.thieu_du_lieu_sau == 0)
    assert (t.tang_tho[same] == t.tang_sua[same]).all(), "sửa nhầm dòng đủ dữ liệu"
    assert (t.tang_sua[ok] >= t.tang_tho[ok] - 1e-9).all(), "bản sửa không được xấu hơn bản thô"
    print("  Kiểm tra bảng học: ĐẠT")


def main():
    panel, sv = build_panel_full()
    t = learning_table(panel, sv, top_k_values(range(FIRST_TRAIN_SEASON, SCORE_SEASON)))
    check(t, panel)
    t.round(5).to_csv(PROCESSED / "bang_hoc_ky_han.csv", index=False, encoding="utf-8-sig")
    pct = lambda x: (np.exp(x) - 1) * 100
    g = t.groupby("ky_han")
    summ = pd.DataFrame({
        "so_dong": g.size(), "so_mua": g.season.nunique(),
        "rot_hang": g.con_hang_nhat.apply(lambda x: (x == 0).sum()),
        "thieu_du_lieu_sau": g.thieu_du_lieu_sau.sum(), "mat_tich": g.mat_tich.sum(),
        "trung_vi_pct": pct(g[TARGET].median()),
        "mat_tren_80pct_tho": g.tang_tho.apply(lambda x: (x < np.log(0.2)).sum()),
        "mat_tren_80pct_sua": g.tang_sua.apply(lambda x: (x < np.log(0.2)).sum()),
    }).round(1)
    summ.to_csv(OUTPUTS / "bang_hoc_tom_tat.csv", encoding="utf-8-sig")
    print(f"\nBẢNG HỌC: {len(t):,} dòng\n{summ.to_string()}")
    vd = t[(t.ky_han == 2) & (t.thieu_du_lieu_sau == 1)].nlargest(6, "squad_value")
    print("\nVí dụ (2 năm):\n" + vd.assign(tho=pct(vd.tang_tho).round(), sua=pct(vd.tang_sua).round())
          [["club_name", "season", "so_cau_thu_sau", "tho", "sua"]].to_string(index=False))


if __name__ == "__main__":
    main()
