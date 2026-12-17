"""Bước 2: đổi chỉ số thành điểm 0-100, gộp thành điểm trụ cột và điểm tổng FIPS.
Bước 3: kiểm chứng ngược (backtest) xem điểm cao có thật sự đi kèm tăng giá trị không.
"""
import numpy as np
import pandas as pd

from config import PILLARS


def score(panel: pd.DataFrame, weights: dict, pillars: dict = PILLARS) -> pd.DataFrame:
    """Thêm cột điểm từng trụ cột và cột FIPS (0-100) vào panel.

    Mỗi chỉ số -> thứ hạng phần trăm trong cùng mùa (0-100, cao = tốt).
    CLB thiếu một chỉ số thì trụ cột lấy trung bình các chỉ số còn lại.
    """
    out = panel.copy()
    for pk, p in pillars.items():
        cols = []
        for ind, direction in p["chi_so"].items():
            c = f"s_{ind}"
            out[c] = out.groupby("season")[ind].rank(pct=True, ascending=direction > 0) * 100
            cols.append(c)
        out[pk] = out[cols].mean(axis=1)
    out["FIPS"] = weighted_total(out, weights)
    return out


def weighted_total(df: pd.DataFrame, weights: dict) -> pd.Series:
    w = pd.Series(weights, dtype=float)
    w = w[w > 0]
    vals = df[w.index]
    wsum = vals.notna().mul(w, axis=1).sum(axis=1)
    return vals.mul(w, axis=1).sum(axis=1) / wsum


def backtest(scored: pd.DataFrame, target: str, seasons, cols) -> pd.DataFrame:
    """Với mỗi mùa: tương quan thứ hạng (Spearman) giữa điểm và mức tăng giá trị sau đó,
    và chênh lệch tăng giá trị giữa nhóm 20% điểm cao nhất và 20% thấp nhất."""
    rows = []
    for s in seasons:
        d = scored[(scored.season == s) & scored[target].notna()]
        for c in cols:
            dd = d[d[c].notna()]
            q = dd[c].rank(pct=True)
            top, bot = dd[target][q > 0.8], dd[target][q <= 0.2]
            rows.append({
                "season": s, "diem": c, "n": len(dd),
                "spearman": dd[c].corr(dd[target], method="spearman"),
                "tang_TB_top20_pct": (np.exp(top.mean()) - 1) * 100,
                "tang_TB_bot20_pct": (np.exp(bot.mean()) - 1) * 100,
                "ty_le_top20_hon_trung_vi": (top > dd[target].median()).mean() * 100,
            })
    return pd.DataFrame(rows)


def data_weights(scored: pd.DataFrame, target: str, seasons, pillars: dict = PILLARS) -> dict:
    """Trọng số "HỌC TỪ DỮ LIỆU" (cách đã chốt ở bước 3.2, ngày 17/12/2026):
    trụ cột nào dự báo tốt hơn (Spearman trung bình theo mùa giữa điểm trụ cột và mục tiêu) thì nặng hơn;
    trụ cột dự báo ngược -> 0. Chỉ dùng các mùa trong `seasons` (phải là mùa ĐÃ BIẾT kết quả)."""
    P = list(pillars)
    d = scored[scored.season.isin(list(seasons))].dropna(subset=[target])
    if d.season.nunique() == 0:
        return {k: 1 / len(P) for k in P}
    ic = (d.groupby("season")
            .apply(lambda g: g[P].corrwith(g[target], method="spearman"), include_groups=False).mean())
    ic = ic.clip(lower=0)
    if ic.sum() <= 0:
        return {k: 1 / len(P) for k in P}
    return (ic / ic.sum()).reindex(P).fillna(0).to_dict()


def walk_forward_fips(scored: pd.DataFrame, target: str, horizon: int, first_learn: int,
                      pillars: dict = PILLARS) -> pd.Series:
    """FIPS theo trọng số học từ dữ liệu, KHÔNG NHÌN TRƯỚC: mùa t dùng trọng số học từ các mùa
    first_learn .. t - horizon (đã biết kết quả). Chưa có mùa nào để học -> trọng số bằng nhau."""
    out = pd.Series(np.nan, index=scored.index)
    for t in sorted(scored.season.unique()):
        w = data_weights(scored, target, range(first_learn, t - horizon + 1), pillars)
        m = scored.season == t
        out[m] = weighted_total(scored[m], w)
    return out
