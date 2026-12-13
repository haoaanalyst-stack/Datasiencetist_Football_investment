"""Tầng 2: chấm sâu nhóm CLB lớn có dữ liệu tài chính (Deloitte) và định giá (Forbes).

Nhóm Tầng 2 ở mùa s = các CLB trong 12 giải có doanh thu Deloitte đã công bố (khoảng 30 CLB).
Điểm Tầng 2 = 7 trụ cột Tầng 1 + 2 trụ cột mới, tất cả xếp hạng lại TRONG nhóm này.
"""
import numpy as np
import pandas as pd

from config import PILLARS
from scoring import weighted_total

PILLARS_T2 = {
    "P8_tai_chinh_that": {
        "ten": "Tài chính thật (Deloitte)",
        "chi_so": {
            "log_revenue": +1,            # doanh thu (log), mùa gần nhất đã công bố
            "revenue_growth_3y": +1,      # tăng trưởng doanh thu 3 mùa
        },
    },
    "P9_dinh_gia": {
        "ten": "Định giá hấp dẫn (Forbes)",
        "chi_so": {
            "ev_revenue": -1,             # giá trị CLB / doanh thu: càng thấp càng "rẻ"
            "asset_cover": +1,            # giá trị đội hình / giá trị CLB: tài sản cầu thủ đỡ giá mua
        },
    },
}


def add_finance_features(panel: pd.DataFrame, fin: pd.DataFrame) -> pd.DataFrame:
    f = fin.copy()
    f.loc[f.forbes_revenue_usd_m <= 0, "forbes_revenue_usd_m"] = np.nan
    prev = f[["club_id", "season", "revenue_eur_m"]].assign(season=lambda d: d.season + 3)
    f = f.merge(prev.rename(columns={"revenue_eur_m": "_rev_3y_truoc"}), on=["club_id", "season"], how="left")
    f["log_revenue"] = np.log(f.revenue_eur_m)
    f["revenue_growth_3y"] = np.log(f.revenue_eur_m / f._rev_3y_truoc)
    f["ev_revenue"] = f.forbes_value_usd_m / f.forbes_revenue_usd_m
    f["operating_margin"] = f.operating_income_usd_m / f.forbes_revenue_usd_m
    keep = ["club_id", "season", "revenue_eur_m", "rev_Br_eur_m", "rev_Ma_eur_m", "rev_Cm_eur_m",
            "forbes_value_usd_m", "forbes_value_eur_m", "debt_pct_value", "operating_margin",
            "log_revenue", "revenue_growth_3y", "ev_revenue"]
    out = panel.merge(f[keep], on=["club_id", "season"], how="left")
    out["asset_cover"] = out.squad_value / (out.forbes_value_eur_m * 1e6)
    return out


def score_tier2(panel_fin: pd.DataFrame, weights: dict) -> pd.DataFrame:
    """Xếp hạng lại mọi chỉ số trong nhóm Tầng 2 của từng mùa."""
    t2 = panel_fin[panel_fin.revenue_eur_m.notna()].copy()
    allp = {**PILLARS, **PILLARS_T2}
    for pk, p in allp.items():
        cols = []
        for ind, direction in p["chi_so"].items():
            c = f"t2_{ind}"
            t2[c] = t2.groupby("season")[ind].rank(pct=True, ascending=direction > 0) * 100
            cols.append(c)
        t2[f"T2_{pk}"] = t2[cols].mean(axis=1)
    w = {f"T2_{k}": weights.get(k, 1.0) for k in allp}
    t2["FIPS_T2"] = weighted_total(t2, w)
    # Để so sánh: điểm Tầng 1 (chỉ 7 trụ cột) nhưng xếp hạng lại trong cùng nhóm
    t2["FIPS_T1_trong_nhom"] = weighted_total(t2, {f"T2_{k}": weights.get(k, 1.0) for k in PILLARS})
    return t2


def forbes_growth(panel_fin: pd.DataFrame, fin: pd.DataFrame, horizon: int) -> pd.Series:
    """Biến kiểm chứng phụ: log(giá trị Forbes mùa s+h / mùa s), tính bằng USD."""
    fut = fin[["club_id", "season", "forbes_value_usd_m"]].dropna().copy()
    fut["season"] -= horizon
    m = panel_fin[["club_id", "season", "forbes_value_usd_m"]].merge(
        fut.rename(columns={"forbes_value_usd_m": "_fut"}), on=["club_id", "season"], how="left")
    return pd.Series(np.log(m._fut / m.forbes_value_usd_m).values, index=panel_fin.index)
