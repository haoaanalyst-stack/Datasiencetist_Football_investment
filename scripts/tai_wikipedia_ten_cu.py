"""Bổ sung lượt xem Wikipedia dưới TÊN CŨ của trang (sửa lỗi đổi tên trang).

Vì sao cần: API lượt xem chỉ đếm theo đúng tên trang. Khi trang đổi tên (vd. "Juventus F.C." -> "Juventus FC"
năm 2021), lượt xem TRƯỚC khi đổi nằm dưới tên cũ. Chỉ tải tên hiện tại thì lượt xem các năm trước bị thiếu
gần hết, chỉ số tăng trưởng thương hiệu sẽ sai (vd. Juventus "tăng" 270 lần).

Cách làm (chỉ với trang có bước nhảy lượt xem bất thường > 3 lần giữa 2 nửa năm liền nhau):
  1. Lấy mọi trang chuyển hướng (redirect) về trang hiện tại.
  2. Giữ redirect nào do DI CHUYỂN TRANG tạo ra (Wikipedia tự gắn thể loại "Redirects from moves" /
     "Trang đổi hướng từ việc di chuyển", hoặc sửa đổi gần nhất ghi "moved page [[tên cũ]] to ...")
     -> chắc chắn đó là tên cũ của trang.
  3. Tải lượt xem theo tháng của các tên cũ đó.
Một lượt xem qua trang chuyển hướng chỉ được đếm cho tên chuyển hướng, không đếm cho trang đích,
nên cộng (tên hiện tại + tên cũ) không bị đếm trùng.

Chạy: python scripts/tai_wikipedia_ten_cu.py   (chạy lại được, phần đã tải được bỏ qua)
Kết quả: data/raw/nguon_goc/wikipedia_luot_xem/ten_cu_cua_trang.csv, luot_xem_ten_cu.csv
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tai_wikipedia_luot_xem import END, OUT, START, get, pageviews  # noqa: E402

MAP_FILE = OUT / "ten_cu_cua_trang.csv"
PV_FILE = OUT / "luot_xem_ten_cu.csv"
CACHE = OUT / "_dang_tai_ten_cu.csv"
JUMP = 3


def suspicious_pages(pv: pd.DataFrame, lang: str) -> list:
    months = pd.period_range("2015-07", "2026-11", freq="M").strftime("%Y%m")
    x = (pv[pv.ngon_ngu == lang].pivot_table(index="trang", columns="thang", values="luot_xem")
           .reindex(columns=months).fillna(0))
    out = []
    for title, r in zip(x.index, x.values):
        best = max(((np.median(r[t:t + 6]) + 10) / (np.median(r[t - 6:t]) + 10) for t in range(6, len(r) - 6)),
                   default=0)
        if best > JUMP:
            out.append(title)
    return out


def redirects(lang: str, titles: list) -> pd.DataFrame:
    rows = []
    for i in range(0, len(titles), 50):
        params = {"action": "query", "titles": "|".join(titles[i:i + 50]), "prop": "redirects",
                  "rdlimit": "max", "rdnamespace": 0, "format": "json", "redirects": 1}
        while True:
            d = get(f"https://{lang}.wikipedia.org/w/api.php", params=params).json()
            norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
            for p in d["query"]["pages"].values():
                for r in p.get("redirects", []):
                    rows.append((lang, norm.get(p["title"], p["title"]), r["title"]))
            if "continue" not in d:
                break
            params.update(d["continue"])
        time.sleep(0.2)
    return pd.DataFrame(rows, columns=["ngon_ngu", "trang", "redirect"])


MOVE_CAT = {"en": "Category:Redirects from moves", "vi": "Thể loại:Trang đổi hướng từ việc di chuyển"}
MOVE_WORDS = {"en": "moved page [[", "vi": "đã đổi [["}


def former_titles(lang: str, titles: list) -> set:
    """Redirect nào là TÊN CŨ: thuộc thể loại 'đổi hướng do di chuyển trang', hoặc sửa đổi gần nhất của nó là
    chính lần di chuyển ("X moved page [[tên]] to ..."). Hỏi 50 trang một lần."""
    found = set()
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        d = get(f"https://{lang}.wikipedia.org/w/api.php",
                params={"action": "query", "titles": "|".join(chunk), "prop": "categories|revisions",
                        "rvprop": "comment", "clcategories": MOVE_CAT[lang], "format": "json"}).json()
        for p in d["query"]["pages"].values():
            com = " ".join(r.get("comment", "") for r in p.get("revisions", []))
            if p.get("categories") or f"{MOVE_WORDS[lang]}{p['title']}]]" in com:
                found.add(p["title"])
        time.sleep(1)
    return found


def main():
    pv = pd.read_csv(OUT / "luot_xem_theo_thang.csv", dtype={"thang": str})
    pages = pd.read_csv(OUT / "clb_trang_wikipedia.csv")
    if MAP_FILE.exists():
        m = pd.read_csv(MAP_FILE)
    else:
        found = []
        for lang in ("en", "vi"):
            sus = suspicious_pages(pv, lang)
            rd = redirects(lang, [t.replace("_", " ") for t in sus])
            print(f"{lang}: {len(sus)} trang có bước nhảy bất thường, {len(rd)} trang chuyển hướng cần xét")
            ok = former_titles(lang, sorted(rd.redirect.unique()))
            found += [(lang, t, r) for t, r in zip(rd.trang, rd.redirect) if r in ok]
            print(f"  -> {len(ok)} tên cũ")
        m = pd.DataFrame(found, columns=["ngon_ngu", "trang", "ten_cu"])
        key = pages[["club_id", "ngon_ngu", "trang"]].assign(trang=lambda d: d.trang.str.replace("_", " "))
        m = m.merge(key, on=["ngon_ngu", "trang"], how="left")
        m.to_csv(MAP_FILE, index=False, encoding="utf-8-sig")
    print(f"Tên cũ đã xác nhận (trang chuyển hướng do di chuyển trang): {len(m)} (cho {m.groupby(['ngon_ngu', 'trang']).ngroups} trang)")

    done = set()
    if CACHE.exists():
        done = set(zip(*[pd.read_csv(CACHE).get(c, pd.Series(dtype=str)) for c in ("ngon_ngu", "ten_cu")]))
    for k, r in enumerate(m.itertuples(), 1):
        if (r.ngon_ngu, r.ten_cu) in done:
            continue
        rows = [(r.club_id, r.ngon_ngu, r.ten_cu, t, v) for t, v in pageviews(r.ngon_ngu, r.ten_cu.replace(" ", "_"))] \
            or [(r.club_id, r.ngon_ngu, r.ten_cu, "", 0)]
        pd.DataFrame(rows, columns=["club_id", "ngon_ngu", "ten_cu", "thang", "luot_xem"]).to_csv(
            CACHE, mode="a", header=not CACHE.exists(), index=False, encoding="utf-8")
        if k % 50 == 0:
            print(f"  đã tải {k}/{len(m)} tên cũ")
        time.sleep(0.4)
    out = pd.read_csv(CACHE, dtype={"thang": str})
    out = out[out.thang.notna() & (out.thang != "")]
    out.to_csv(PV_FILE, index=False, encoding="utf-8-sig")
    CACHE.unlink()
    print(f"-> {len(out):,} dòng lượt xem dưới tên cũ")


if __name__ == "__main__":
    main()
