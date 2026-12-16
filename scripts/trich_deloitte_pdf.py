"""Trích doanh thu theo nguồn (vé / bản quyền / thương mại) từ PDF Deloitte Money League.

Chạy:  python scripts/trich_deloitte_pdf.py
Kết quả: data/raw/trich_xuat/deloitte_doanh_thu_theo_nguon.csv

Cách làm (vì số liệu nằm trong biểu đồ tròn, không nằm trong bảng):
  1. Trên trang của từng CLB, tìm 3 ô chú thích màu cạnh chữ Matchday / Broadcast / Commercial.
  2. Tìm các miếng biểu đồ tròn có đúng 3 màu đó.
  3. Mỗi con số "€xxx.xm" được gán cho miếng biểu đồ gần nó nhất.
  4. Kiểm tra: tổng 3 nguồn phải khớp tổng doanh thu Wikipedia (sai lệch <= 1%),
     không khớp thì ghi rõ ở cột `kiem_tra`.
Bản 2014 và 2019 có sẵn bảng tổng hợp nên đọc thẳng từ bảng đó.
"""
import math
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd
import pdfplumber

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "data" / "raw" / "nguon_goc" / "deloitte_money_league"
WIKI = ROOT / "data" / "raw" / "trich_xuat"
OUT = WIKI / "deloitte_doanh_thu_theo_nguon.csv"
LABELS = {"matchday": "matchday", "broadcast": "broadcast", "broadcasting": "broadcast",
          "commercial": "commercial"}
AMOUNT = re.compile(r"^€(\d{1,3}(?:,\d{3})*(?:\.\d)?)m$")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\[.*?\]", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def wiki_totals(season: int) -> pd.DataFrame:
    f = next(WIKI.glob(f"wiki_deloitte_money_league_*_{season}_{(season + 1) % 100:02d}.csv"))
    d = pd.read_csv(f)
    tot = [c for c in d.columns if c.startswith("Revenue")][0]
    d = d[["Club", tot]].rename(columns={"Club": "club", tot: "tong_wiki"})
    d["club"] = d.club.astype(str).str.replace(r"\[.*?\]", "", regex=True).str.strip()
    d["key"] = d.club.map(norm)
    d["tong_wiki"] = pd.to_numeric(d.tong_wiki.astype(str).str.replace(r"\[.*?\]|,", "", regex=True)
                                   .str.extract(r"([\d.]+)")[0], errors="coerce")
    return d


def col(c):
    """Màu có thể là số (thang xám), bộ 3 (RGB) hoặc bộ 4 (CMYK) -> luôn trả về tuple."""
    if c is None:
        return ()
    return tuple(c) if isinstance(c, (list, tuple)) else (float(c),)


def close(c1, c2, tol=0.03):
    if not c1 or not c2 or len(c1) != len(c2) or len(c1) == 1:
        return False
    # Màu RGB/CMYK nằm trong 0-1; màu Lab có giá trị lớn (0-100) -> dùng sai số rộng hơn
    return all(abs(a - b) <= (tol if max(abs(a), abs(b)) <= 1 else 1.5) for a, b in zip(c1, c2))


def dist_to_box(x, y, o):
    dx = max(o["x0"] - x, 0, x - o["x1"])
    dy = max(o["top"] - y, 0, y - o["bottom"])
    return math.hypot(dx, dy)


def find_club(text: str, clubs: pd.DataFrame):
    head = norm(text[:300])
    best = None
    for c, k in zip(clubs.club, clubs.key):
        short = k.replace("fc ", "").replace(" fc", "")
        for cand in {k, short}:
            if cand and re.search(rf"\b{re.escape(cand)}\b", head):
                if best is None or len(cand) > len(best[1]):
                    best = (c, cand)
    return best[0] if best else None


def profile_page(page, clubs):
    words = page.extract_words(extra_attrs=["non_stroking_color", "size"])
    legend = {}
    for w in words:
        lab = LABELS.get(w["text"].lower())
        if not lab or lab in legend:
            continue
        # ô màu chú thích: hình nhỏ nằm ngay bên trái chữ, cùng dòng
        for o in page.rects + page.curves:
            if (o["x1"] <= w["x0"] + 1 and w["x0"] - o["x1"] < 12 and abs(o["top"] - w["top"]) < 6
                    and o["width"] < 15 and o.get("non_stroking_color")):
                legend[lab] = col(o["non_stroking_color"])
                break
    if len(legend) < 3:
        return None
    segs = [(lab, o) for o in page.curves for lab, c in legend.items()
            if close(col(o.get("non_stroking_color")), c) and o["width"] * o["height"] > 20]
    if not segs:
        return None
    # Mỗi con số được gán cho miếng biểu đồ (cùng màu chú thích) nằm gần nó nhất
    out = {}
    for w in words:
        m = AMOUNT.match(w["text"])
        if not m or w["size"] > 9.5:
            continue
        x, y = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
        lab, o = min(segs, key=lambda s: dist_to_box(x, y, s[1]))
        if dist_to_box(x, y, o) < 45 and lab not in out:
            out[lab] = float(m.group(1).replace(",", ""))
    if len(out) < 3:
        return None
    club = find_club(page.extract_text() or "", clubs)
    return (club, out) if club else None


def label_page(page, clubs):
    """Kiểu 2016/2017: chữ 'Matchday' rồi số '€xxx.xm' ngay bên phải hoặc ngay bên dưới."""
    words = page.extract_words(extra_attrs=["size"])
    out = {}
    for w in words:
        if not w["text"][:1].isupper():
            continue  # chữ thường = nằm trong đoạn văn, không phải nhãn biểu đồ
        lab = LABELS.get(w["text"].lower())
        if not lab or lab in out:
            continue
        for v in words:
            m = AMOUNT.match(v["text"])
            if not m:
                continue
            right = abs(v["top"] - w["top"]) < 3 and 0 < v["x0"] - w["x1"] < 60
            below = abs(v["x0"] - w["x0"]) < 3 and 0 < v["top"] - w["bottom"] < 15
            if right or below:
                out[lab] = float(m.group(1).replace(",", ""))
                break
    if len(out) < 3:
        return None
    club = find_club(page.extract_text() or "", clubs)
    return (club, out) if club else None


def summary_table(page, clubs):
    """Bản 2014 / 2019: bảng 'revenue by source' -> dòng 'Tên CLB a b c tổng'."""
    rows = {}
    for line in (page.extract_text() or "").split("\n"):
        m = re.match(r"^(?:\d{1,2}\s+)?(\D+?)\s?((?:\d{1,3}(?:\.\d)?\s+){2,3}\d{1,3}(?:\.\d)?)(?:\s|$)", line.strip())
        if not m:
            continue
        nums = [float(v) for v in m.group(2).split()]
        name = norm(m.group(1))
        hit = clubs[clubs.key == name]
        if hit.empty:
            hit = clubs[clubs.key.str.contains(rf"\b{re.escape(name)}\b", regex=True)] if name else hit
        if hit.empty or len(nums) != 4:
            continue  # dòng chỉ có 3 số: nhãn bị khuất trên biểu đồ -> bỏ, không đoán
        rows[hit.club.iloc[0]] = dict(zip(["matchday", "broadcast", "commercial"], nums[:3]))
    return rows


def main():
    rows = []
    for pdf_path in sorted(PDF_DIR.glob("DFML_*.pdf")):
        edition = int(pdf_path.stem.split("_")[1])
        season = edition - 2
        clubs = wiki_totals(season)
        found = {}
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                if edition in (2014, 2019) and re.search(r"revenues? (by source|profile)", text):
                    for c, v in summary_table(page, clubs).items():
                        found.setdefault(c, (v, i + 1, "bang_tong_hop"))
                    continue
                r = profile_page(page, clubs)
                how = "trang_CLB_bieu_do_tron"
                if not r:
                    r, how = label_page(page, clubs), "trang_CLB_nhan_chu"
                if r:
                    found.setdefault(r[0], (r[1], i + 1, how))
        for c, (v, pg, how) in found.items():
            rows.append({"mua": f"{season}/{(season + 1) % 100:02d}", "club": c, **v,
                         "trang_pdf": pg, "cach_doc": how,
                         "source_file": f"nguon_goc/deloitte_money_league/{pdf_path.name}"})
        print(f"  {pdf_path.name} (mùa {season}/{(season + 1) % 100:02d}): đọc được {len(found)} CLB")

    df = pd.DataFrame(rows)
    tot = pd.concat([wiki_totals(int(s[:4])).assign(mua=s) for s in df.mua.unique()])
    df = df.merge(tot[["mua", "club", "tong_wiki"]], on=["mua", "club"], how="left")
    df["tong_3_nguon"] = df[["matchday", "broadcast", "commercial"]].sum(axis=1).round(1)
    df["lech_pct"] = ((df.tong_3_nguon / df.tong_wiki - 1) * 100).round(2)
    df["kiem_tra"] = df.lech_pct.abs().le(1.0).map({True: "khop", False: "LECH - xem lai PDF"})

    # Sửa tay các dòng máy đọc sai, theo bảng đã đối chiếu từng trang PDF (giữ nguyên lý do và trang)
    fix = pd.read_csv(WIKI / "deloitte_sua_tay.csv")
    for r in fix.itertuples():
        m = (df.mua == r.mua) & (df.club == r.club)
        df.loc[m, ["matchday", "broadcast", "commercial"]] = [r.matchday_dung, r.broadcast_dung, r.commercial_dung]
        df.loc[m, "cach_doc"] = "sua_tay_doi_chieu_PDF"
        df.loc[m, "tong_3_nguon"] = round(r.matchday_dung + r.broadcast_dung + r.commercial_dung, 1)
        df.loc[m, "lech_pct"] = ((df.loc[m, "tong_3_nguon"] / df.loc[m, "tong_wiki"] - 1) * 100).round(2)
        ok = abs(r.matchday_dung + r.broadcast_dung + r.commercial_dung - r.tong_tren_PDF) < 0.15
        df.loc[m, "kiem_tra"] = ("khop" if df.loc[m, "lech_pct"].abs().le(1.0).all()
                                 else "khop PDF (Wikipedia ghi tong khac)") if ok else "LECH - xem lai PDF"
    print(f"  Đã sửa tay {len(fix)} dòng theo deloitte_sua_tay.csv")
    df = df.sort_values(["mua", "tong_wiki"], ascending=[True, False])
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"-> {OUT.relative_to(ROOT)}: {len(df)} dòng, khớp tổng Wikipedia: "
          f"{(df.kiem_tra == 'khop').sum()}, khớp PDF nhưng Wikipedia ghi khác: "
          f"{(df.kiem_tra == 'khop PDF (Wikipedia ghi tong khac)').sum()}, "
          f"lệch: {df.kiem_tra.str.startswith('LECH').sum()}")


if __name__ == "__main__":
    main()
