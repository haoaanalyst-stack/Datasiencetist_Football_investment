"""Bước 2.4: chỉ số về GIẢI ĐẤU và TỶ GIÁ.

Cạnh tranh giải (tính từ bảng xếp hạng, mỗi giải-mùa):
  league_balance        độ đồng đều: độ lệch chuẩn điểm/trận giữa các đội trong giải (thấp = cân bằng)
  league_champions_5y   số nhà vô địch khác nhau trong 5 mùa gần nhất (nhiều = khó đoán)
  Hướng chưa rõ: giải cân bằng giúp CLB tầm trung dễ vươn lên, nhưng cũng dễ tụt -> bước 2.5 kiểm tra.

Rủi ro tỷ giá (giá trị CLB tính bằng €, nhưng doanh thu ở giải Anh/Scotland tính bằng £,
Thổ Nhĩ Kỳ bằng lira, Đan Mạch bằng krone):
  fx_volatility_3y      độ biến động năm hoá của tỷ giá đồng tiền giải đấu / € trong 3 năm trước ngày chốt
  fx_change_3y          đồng tiền đó mất / tăng giá bao nhiêu so với € trong 3 năm (âm = mất giá)
  Giải dùng € có cả hai = 0 (không có rủi ro tỷ giá).
"""
import numpy as np
import pandas as pd

from config import ROOT

CURRENCY = {"GB1": "GBP", "SC1": "GBP", "TR1": "TRY", "DK1": "DKK"}     # các giải còn lại dùng €


def league_competition(panel: pd.DataFrame) -> pd.DataFrame:
    lg = panel.groupby(["competition_id", "season"]).agg(league_balance=("ppg", "std")).reset_index()
    champ = panel[panel["rank"] == 1][["competition_id", "season", "club_id"]]
    rows = []
    for (c, s) in lg[["competition_id", "season"]].itertuples(index=False):
        w = champ[(champ.competition_id == c) & champ.season.between(s - 4, s)]
        rows.append(w.club_id.nunique() if w.season.nunique() == 5 else np.nan)
    lg["league_champions_5y"] = rows
    return lg


def fx_risk(panel: pd.DataFrame, cutoff) -> pd.DataFrame:
    fx = pd.read_csv(ROOT / "data" / "raw" / "trich_xuat" / "ty_gia_eur_hang_ngay.csv", parse_dates=["date"])
    rows = []
    for (c, s) in panel[["competition_id", "season"]].drop_duplicates().itertuples(index=False):
        cur = CURRENCY.get(c)
        if cur is None:
            rows.append((c, s, 0.0, 0.0))
            continue
        end = cutoff(s)
        x = fx[(fx.currency == cur) & (fx.date > end - pd.DateOffset(years=3)) & (fx.date <= end)].sort_values("date")
        if len(x) < 500:                      # dữ liệu tỷ giá bắt đầu 01/2012 -> mùa đầu chưa đủ 3 năm
            rows.append((c, s, np.nan, np.nan))
            continue
        r = np.log(x.units_per_eur).diff().dropna()
        # units_per_eur tăng = đồng tiền đó MẤT giá -> đổi dấu để "âm = mất giá"
        rows.append((c, s, r.std() * np.sqrt(252), -np.log(x.units_per_eur.iloc[-1] / x.units_per_eur.iloc[0])))
    return pd.DataFrame(rows, columns=["competition_id", "season", "fx_volatility_3y", "fx_change_3y"])


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    from features import _cutoff
    p = pd.read_csv(ROOT / "data" / "processed" / "club_season_panel.csv")
    lc = league_competition(p)
    fr = fx_risk(p, _cutoff)
    print(lc[lc.season == 2025].round(3).to_string(index=False))
    print(fr[fr.season.isin([2018, 2025]) & fr.fx_volatility_3y.gt(0)].round(3).to_string(index=False))
