"""Trích bảng từ các file gốc trong data/raw/nguon_goc sang CSV trong data/raw/trich_xuat.

Chạy:  python scripts/trich_xuat_nguon.py

File gốc KHÔNG bị sửa. Mỗi bảng CSV có cột `source_file` để đối chiếu ngược về file gốc.
Luôn mở file gốc ra kiểm tra lại vài con số sau khi trích.
"""
import re
import sys
from io import StringIO
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
GOC = ROOT / "data" / "raw" / "nguon_goc"
OUT = ROOT / "data" / "raw" / "trich_xuat"

# Trang Wikipedia -> chỉ giữ bảng có các từ khoá này trong tiêu đề cột
WIKI = {
    "Deloitte_Football_Money_League.html": ("wiki_deloitte_money_league", ["club", "revenue"]),
    "Forbes_list_of_the_most_valuable_football_clubs.html": ("wiki_forbes_gia_tri_clb", ["team", "value"]),
    "Multi-club_ownership.html": ("wiki_so_huu_nhieu_clb", ["club"]),
    "List_of_owners_of_English_football_clubs.html": ("wiki_chu_so_huu_clb_anh", ["club"]),
    "UEFA_coefficient.html": ("wiki_he_so_uefa", ["club"]),
}


def save(df: pd.DataFrame, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.csv"
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  -> {path.relative_to(ROOT)}  ({len(df):,} dòng)")


def flat_columns(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [" | ".join(dict.fromkeys(str(c) for c in col if "Unnamed" not in str(c)))
                      for col in df.columns]
    df.columns = [str(c).strip() for c in df.columns]
    return df


def _slug(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "_", text).strip("_")[:40] or "khong_tieu_de"


def wikipedia() -> None:
    print("Wikipedia:")
    for fname, (prefix, keys) in WIKI.items():
        html = (GOC / "wikipedia" / fname).read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "lxml")
        tables = soup.select("table.wikitable")
        kept = 0
        for i, tag in enumerate(tables):
            try:
                t = flat_columns(pd.read_html(StringIO(str(tag)))[0])
            except ValueError:
                continue
            header = " ".join(t.columns).lower()
            if len(t) < 3 or not all(k in header for k in keys):
                continue
            # Tiêu đề bảng = chú thích bảng, nếu không có thì lấy tiêu đề mục ngay phía trên
            cap = tag.find("caption")
            head = tag.find_previous(["h2", "h3", "h4"])
            title = (cap or head).get_text(" ", strip=True) if (cap or head) else ""
            if cap and head:
                title = f"{head.get_text(' ', strip=True)} - {cap.get_text(' ', strip=True)}"
            kept += 1
            t.insert(0, "tieu_de_bang", title)
            t.insert(0, "source_file", f"nguon_goc/wikipedia/{fname} (bảng wikitable số {i})")
            save(t, f"{prefix}_{kept:02d}_{_slug(title)}")
        print(f"  {fname}: giữ {kept}/{len(tables)} bảng")


def ecb() -> None:
    print("Tỷ giá ECB:")
    frames = []
    for f in sorted((GOC / "ecb_ty_gia").glob("ECB_EUR_*_hang_ngay.csv")):
        d = pd.read_csv(f, usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"])
        d["source_file"] = f"nguon_goc/ecb_ty_gia/{f.name}"
        frames.append(d)
    fx = pd.concat(frames).rename(columns={"CURRENCY": "currency", "TIME_PERIOD": "date",
                                           "OBS_VALUE": "units_per_eur"})
    fx = fx.dropna(subset=["units_per_eur"]).sort_values(["currency", "date"])
    save(fx, "ty_gia_eur_hang_ngay")


if __name__ == "__main__":
    wikipedia()
    ecb()
