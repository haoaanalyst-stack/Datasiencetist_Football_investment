"""Dữ liệu tài chính cho Tầng 2: doanh thu Deloitte + định giá Forbes, ghép vào club_id.

Đọc các bảng đã trích ở data/raw/trich_xuat (xem scripts/trich_xuat_nguon.py).

Chống "nhìn trước tương lai" khi chấm điểm mùa s (ngày chốt 30/6 năm s+1):
  * Deloitte: doanh thu mùa s chỉ được công bố vào tháng 1 năm s+2
      -> ở mùa s chỉ dùng doanh thu của mùa s-1.
  * Forbes: danh sách năm Y công bố khoảng tháng 4-5 năm Y
      -> gán cho mùa s = Y-1 (đã biết trước ngày chốt 30/6 năm Y).
"""
import glob
import re
import unicodedata

import numpy as np
import pandas as pd

from config import ROOT

TRICH = ROOT / "data" / "raw" / "trich_xuat"

# Tên trong nguồn -> tên CLB trong Transfermarkt (khi không tự ghép được)
MANUAL = {
    "Ajax": "Ajax Amsterdam",
    "Beşiktaş": "Beşiktaş Jimnastik Kulübü",
    "Bordeaux": "FC Girondins Bordeaux",
    "Internazionale": "Inter Milan",
    "Inter Milan": "Inter Milan",
    "Lazio": "Società Sportiva Lazio S.p.A.",
    "Lyon": "Olympique Lyon",
    "Olympique Lyonnais": "Olympique Lyon",
    "Marseille": "Olympique Marseille",
    "Olympique de Marseille": "Olympique Marseille",
    "Roma": "Associazione Sportiva Roma",
    "Atalanta": "Atalanta BC",
    "Fiorentina": "ACF Fiorentina",
}
# Tên cố ý KHÔNG ghép (CLB ngoài 12 giải, dễ bị ghép nhầm)
NOT_EUROPE = {"Inter Miami", "Atlanta United", "Austin FC", "Corinthians", "D.C. United", "Flamengo",
              "LA Galaxy", "Los Angeles FC", "New York City FC", "Seattle Sounders",
              "Zenit Saint Petersburg"}


def _clean(s) -> str:
    return re.sub(r"\[.*?\]", "", str(s)).strip()


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(fc|cf|ac|sc|sl|afc|ssc|ss|sv|club|de|calcio|cp)\b", " ", s)
    s = s.replace("munich", "munchen").replace("&", "and")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _num(x) -> float:
    """'1,161.0' / '−145' / '—' -> số."""
    s = str(x).replace(",", "").replace("−", "-").replace("–", "-").strip()
    s = re.sub(r"\[.*?\]", "", s)
    try:
        return float(s)
    except ValueError:
        return np.nan


def name_mapping(source_names, clubs: pd.DataFrame) -> pd.DataFrame:
    """Bảng ghép tên: tên nguồn -> club_id, kèm cách ghép để kiểm tra tay."""
    by_norm = clubs.assign(n=clubs.club_name.map(_norm)).drop_duplicates("n").set_index("n")
    by_name = clubs.drop_duplicates("club_name").set_index("club_name")
    rows = []
    names = {str(x).strip() for x in source_names if pd.notna(x)} - {"", "nan"}   # bỏ dòng trống
    for s in sorted(names):
        if s in NOT_EUROPE:
            rows.append((s, np.nan, "", "bỏ qua: ngoài 12 giải"))
        elif s in MANUAL and MANUAL[s] in by_name.index:
            rows.append((s, by_name.loc[MANUAL[s], "club_id"], MANUAL[s], "ghép tay"))
        elif _norm(s) in by_norm.index:
            r = by_norm.loc[_norm(s)]
            rows.append((s, r.club_id, r.club_name, "tự động (trùng tên)"))
        else:
            rows.append((s, np.nan, "", "không tìm thấy trong 12 giải"))
    return pd.DataFrame(rows, columns=["ten_nguon", "club_id", "club_name", "cach_ghep"])


def _season_from_file(path: str) -> int:
    return int(re.search(r"_(\d{4})_\d{2}\.csv$", path).group(1))


def load_deloitte() -> pd.DataFrame:
    rows = []
    for f in glob.glob(str(TRICH / "wiki_deloitte_money_league_*_*_*.csv")):
        d = pd.read_csv(f)
        total = next(c for c in d.columns if c.startswith("Revenue") and ("Total" in c or "|" not in c))
        part = {k: next((c for c in d.columns if f"({k})" in c), None) for k in ["Br", "Ma", "Cm"]}
        out = pd.DataFrame({"ten_nguon": d["Club"].map(_clean), "fiscal_season": _season_from_file(f),
                            "revenue_eur_m": d[total].map(_num)})
        for k, c in part.items():
            out[f"rev_{k}_eur_m"] = d[c].map(_num) if c else np.nan
        rows.append(out)
    return pd.concat(rows, ignore_index=True)


def load_forbes() -> pd.DataFrame:
    rows = []
    for f in glob.glob(str(TRICH / "wiki_forbes_gia_tri_clb_*_20??.csv")):
        d = pd.read_csv(f)
        year = int(re.search(r"_(20\d\d)\.csv$", f).group(1))
        vcol = next(c for c in d.columns if c.startswith("Value"))
        scale = 1000 if "billion" in vcol else 1
        col = lambda key: next((c for c in d.columns if key in c.lower()), None)
        out = pd.DataFrame({
            "ten_nguon": d["Team"].map(_clean),
            "forbes_year": year,
            "forbes_value_usd_m": d[vcol].map(_num) * scale,
            "forbes_revenue_usd_m": d[col("revenue")].map(_num) if col("revenue") else np.nan,
            "debt_pct_value": d[col("debt")].map(_num) if col("debt") else np.nan,
            "operating_income_usd_m": d[col("operating")].map(_num) if col("operating") else np.nan,
        })
        rows.append(out)
    return pd.concat(rows, ignore_index=True)


def usd_per_eur() -> pd.Series:
    """Tỷ giá USD/EUR (ECB) tại ngày giao dịch cuối cùng trước 30/6 mỗi năm."""
    fx = pd.read_csv(TRICH / "ty_gia_eur_hang_ngay.csv", parse_dates=["date"])
    fx = fx[fx.currency == "USD"].set_index("date").units_per_eur.sort_index()
    return pd.Series({y: fx[:f"{y}-06-30"].iloc[-1] for y in range(2012, 2028) if len(fx[:f"{y}-06-30"])})


def build_finance(clubs: pd.DataFrame):
    """Trả về (bảng tài chính CLB x mùa đã chống nhìn trước, bảng ghép tên)."""
    dl, fb = load_deloitte(), load_forbes()
    mapping = name_mapping(pd.concat([dl.ten_nguon, fb.ten_nguon]), clubs)
    ids = mapping.dropna(subset=["club_id"]).set_index("ten_nguon").club_id.astype(int)

    dl["club_id"] = dl.ten_nguon.map(ids)
    dl = dl.dropna(subset=["club_id"]).drop_duplicates(["club_id", "fiscal_season"])
    dl["season"] = dl.fiscal_season + 1          # dùng được từ mùa sau (công bố trễ)
    dl = dl.drop(columns=["ten_nguon", "fiscal_season"])

    fb["club_id"] = fb.ten_nguon.map(ids)
    fb = fb.dropna(subset=["club_id"]).drop_duplicates(["club_id", "forbes_year"])
    fb["season"] = fb.forbes_year - 1
    fb = fb.drop(columns=["ten_nguon"])

    fin = dl.merge(fb, on=["club_id", "season"], how="outer")
    fin["club_id"] = fin.club_id.astype(int)
    fx = usd_per_eur()
    fin["forbes_value_eur_m"] = fin.forbes_value_usd_m / fin.season.add(1).map(fx)
    return fin.sort_values(["club_id", "season"]).reset_index(drop=True), mapping
