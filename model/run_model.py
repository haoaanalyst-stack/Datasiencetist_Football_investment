"""Chạy toàn bộ mô hình FIPS:  python model/run_model.py

1. Dựng panel CLB x mùa            -> data/processed/club_season_panel.csv
2. Kiểm chứng ngược 2014-2023        -> outputs/backtest_*.csv
3. Chấm điểm mùa hiện tại           -> outputs/fips_xep_hang_<mùa>.csv
4. Tầng 2: nhóm CLB lớn có tài chính -> outputs/fips_tang2_xep_hang_<mùa>.csv
"""
import numpy as np
import pandas as pd

from config import (BACKTEST_HORIZON, FIRST_SEASON, LOOKBACK, OUTPUTS, PILLARS,
                    PROCESSED, SCORE_SEASON, WEIGHT_METHOD, WEIGHTS)
from features import build_panel_full, future_value_growth
from finance import build_finance
from scoring import backtest, data_weights, score, walk_forward_fips, weighted_total
from tier2 import PILLARS_T2, add_finance_features, forbes_growth, score_tier2

TIERS = [(300e6, "A. Lớn (>300 tr€)"), (100e6, "B. Trung (100-300 tr€)"),
         (30e6, "C. Nhỏ (30-100 tr€)"), (0, "D. Rất nhỏ (<30 tr€)")]


def tier(v):
    if pd.isna(v):
        return "Không rõ"
    return next(name for lo, name in TIERS if v >= lo)


def save(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")   # có BOM để Excel đọc đúng tiếng Việt
    print(f"  -> {path.relative_to(PROCESSED.parents[1])}  ({len(df):,} dòng)")


def main():
    print("1) Dựng bảng CLB x mùa")
    panel, sv = build_panel_full()
    panel["future_growth"] = future_value_growth(panel, sv, BACKTEST_HORIZON)
    save(panel, PROCESSED / "club_season_panel.csv")

    print("\n2) Kiểm chứng ngược (backtest)")
    scored = score(panel, WEIGHTS).rename(columns={"FIPS": "FIPS_bang_nhau"})
    # Trọng số học từ dữ liệu, không nhìn trước (mùa t chỉ học từ mùa <= t - kỳ hạn): để so sánh
    scored["FIPS_hoc"] = walk_forward_fips(scored, "future_growth", BACKTEST_HORIZON, FIRST_SEASON + LOOKBACK - 1)
    # FIPS chính theo cách đã chốt trong config
    so_sanh = "FIPS_bang_nhau" if WEIGHT_METHOD == "hoc_tu_du_lieu" else "FIPS_hoc"
    scored["FIPS"] = scored["FIPS_hoc" if WEIGHT_METHOD == "hoc_tu_du_lieu" else "FIPS_bang_nhau"]
    bt_seasons = list(range(FIRST_SEASON + LOOKBACK - 1, SCORE_SEASON - BACKTEST_HORIZON + 1))
    cols = ["FIPS", so_sanh] + list(PILLARS)
    bt = backtest(scored, "future_growth", bt_seasons, cols)
    split = len(bt_seasons) // 2
    train, test = bt_seasons[:split], bt_seasons[split:]
    learned = data_weights(scored, "future_growth", range(bt_seasons[0], SCORE_SEASON - BACKTEST_HORIZON + 1))
    save(bt, OUTPUTS / "backtest_theo_mua.csv")

    summary = (bt.assign(giai_doan=np.where(bt.season.isin(train), "huan_luyen", "kiem_tra"))
                 .groupby(["diem", "giai_doan"])
                 [["spearman", "tang_TB_top20_pct", "tang_TB_bot20_pct", "ty_le_top20_hon_trung_vi"]]
                 .mean().round(2).reset_index())
    save(summary, OUTPUTS / "backtest_tom_tat.csv")

    # Kiểm tra độ vững: chỉ xét CLB vẫn còn đá giải hạng nhất 2 mùa sau.
    # (CLB xuống hạng bị mất dữ liệu cầu thủ mới -> giá trị bị tụt "giả" một phần.)
    stay = set(zip(panel.club_id, panel.season - BACKTEST_HORIZON))
    scored["future_growth_tru_xuong_hang"] = scored.future_growth.where(
        [k in stay for k in zip(scored.club_id, scored.season)])
    bt_stay = backtest(scored, "future_growth_tru_xuong_hang", test, cols)
    stay_sum = bt_stay.groupby("diem")[["spearman", "tang_TB_top20_pct", "tang_TB_bot20_pct",
                                        "ty_le_top20_hon_trung_vi"]].mean().round(2).reset_index()
    save(stay_sum, OUTPUTS / "backtest_chi_clb_tru_hang.csv")
    print(f"\n  Giai đoạn đầu: {train[0]}-{train[-1]}, giai đoạn sau: {test[0]}-{test[-1]}; FIPS dùng trọng số: {WEIGHT_METHOD}")
    print("  Tham khảo, trọng số nếu học từ dữ liệu:", {k: round(v, 2) for k, v in learned.items()})
    print(summary[summary.giai_doan == "kiem_tra"].drop(columns="giai_doan").to_string(index=False))
    print("\n  Chỉ CLB trụ hạng (mùa kiểm tra):")
    print(stay_sum.to_string(index=False))

    print(f"\n3) Chấm điểm mùa {SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}")
    now = scored[scored.season == SCORE_SEASON].copy()
    now["phan_khuc_gia"] = now.squad_value.map(tier)
    now["gia_tri_doi_hinh_tr_eur"] = (now.squad_value / 1e6).round(1)
    now = now.sort_values("FIPS", ascending=False)
    now["hang_FIPS"] = range(1, len(now) + 1)
    now["hang_trong_phan_khuc"] = now.groupby("phan_khuc_gia").FIPS.rank(ascending=False).astype(int)
    keep = (["hang_FIPS", "club_name", "league_name", "phan_khuc_gia", "hang_trong_phan_khuc",
             "gia_tri_doi_hinh_tr_eur", "FIPS", so_sanh] + list(PILLARS)
            + ["rank", "ppg", "elo", "euro_games_3y", "avg_age", "avg_attendance", "stadium_fill",
               "star_dependence", "manager_changes_3y"])
    rank_tbl = now[keep].round(1)
    rank_tbl[["ppg", "stadium_fill", "star_dependence"]] = now[["ppg", "stadium_fill", "star_dependence"]].round(2)
    rank_tbl["avg_attendance"] = now.avg_attendance.round(0)
    rank_tbl = rank_tbl.rename(columns={p: f"{p} ({PILLARS[p]['ten']})" for p in PILLARS})
    save(rank_tbl, OUTPUTS / f"fips_xep_hang_{SCORE_SEASON}.csv")

    show = ["hang_FIPS", "club_name", "league_name", "gia_tri_doi_hinh_tr_eur", "FIPS"]
    print("\n  TOP 15 tổng thể:")
    print(now[show].head(15).round(1).to_string(index=False))
    for _, name in TIERS:
        sub = now[now.phan_khuc_gia == name]
        print(f"\n  Top 5 phân khúc {name}:")
        print(sub[show].head(5).round(1).to_string(index=False))

    tier2(panel, scored, bt_seasons)


def tier2(panel, scored, bt_seasons):
    print("\n4) Tầng 2: nhóm CLB lớn có dữ liệu tài chính")
    fin, mapping = build_finance(panel[["club_id", "club_name"]].drop_duplicates("club_id"))
    save(mapping, PROCESSED / "ten_clb_ghep.csv")
    save(fin, PROCESSED / "tai_chinh_clb_mua.csv")

    pf = add_finance_features(panel, fin)
    pf["forbes_growth"] = forbes_growth(pf, fin, BACKTEST_HORIZON)
    t2 = score_tier2(pf, WEIGHTS)
    print(f"  Số CLB Tầng 2 mỗi mùa: {t2.groupby('season').size().min()}-{t2.groupby('season').size().max()}")

    cols = ["FIPS_T2", "FIPS_T1_trong_nhom"] + [f"T2_{k}" for k in PILLARS_T2]
    bt = pd.concat([
        backtest(t2, "future_growth", bt_seasons, cols).assign(muc_tieu="gia_tri_doi_hinh"),
        backtest(t2, "forbes_growth", bt_seasons, cols).assign(muc_tieu="gia_tri_forbes"),
    ])
    save(bt, OUTPUTS / "backtest_tang2_theo_mua.csv")
    summ = (bt.groupby(["muc_tieu", "diem"])
              .agg(so_mua=("spearman", "count"), clb_moi_mua=("n", "mean"), spearman=("spearman", "mean"),
                   tang_TB_top20_pct=("tang_TB_top20_pct", "mean"), tang_TB_bot20_pct=("tang_TB_bot20_pct", "mean"))
              .round(2).reset_index())
    save(summ, OUTPUTS / "backtest_tang2_tom_tat.csv")
    print(summ.to_string(index=False))

    now = t2[t2.season == SCORE_SEASON].sort_values("FIPS_T2", ascending=False).copy()
    now["hang_T2"] = range(1, len(now) + 1)
    rank_t1 = scored[scored.season == SCORE_SEASON].set_index("club_id").FIPS.rank(ascending=False)
    now["hang_T1_tren_204"] = now.club_id.map(rank_t1).astype(int)
    allp = {**PILLARS, **PILLARS_T2}
    keep = (["hang_T2", "club_name", "league_name", "FIPS_T2", "FIPS_T1_trong_nhom", "hang_T1_tren_204"]
            + [f"T2_{k}" for k in allp]
            + ["revenue_eur_m", "rev_Br_eur_m", "rev_Ma_eur_m", "rev_Cm_eur_m", "forbes_value_eur_m",
               "ev_revenue", "asset_cover"])
    out = now[keep].copy()
    out["gia_tri_doi_hinh_tr_eur"] = (now.squad_value / 1e6).round(1)
    out = out.round(2).rename(columns={f"T2_{k}": f"{k} ({allp[k]['ten']})" for k in allp})
    save(out, OUTPUTS / f"fips_tang2_xep_hang_{SCORE_SEASON}.csv")
    print(f"\n  Xếp hạng Tầng 2 mùa {SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}:")
    print(now[["hang_T2", "club_name", "FIPS_T2", "hang_T1_tren_204", "revenue_eur_m",
               "forbes_value_eur_m", "ev_revenue"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
