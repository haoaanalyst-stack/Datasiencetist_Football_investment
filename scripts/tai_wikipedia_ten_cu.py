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

Rà soát (--ra-soat): với trang VẪN còn bước nhảy > 4 lần sau khi đã cộng tên cũ, đọc lịch sử sửa đổi của trang
quanh đúng tháng có bước nhảy, tìm dòng "moved page [[A]] to [[B]]". Không có dòng này = lượt xem tăng thật
(vd. Leverkusen vô địch 2024) hoặc trang mới được tạo -> giữ nguyên. Lưu ở ra_soat_buoc_nhay.csv.

Chạy: python scripts/tai_wikipedia_ten_cu.py               (bước chính, chạy lại được)
      python scripts/tai_wikipedia_ten_cu.py --ra-soat     (sau bước chính)
Kết quả: data/raw/nguon_goc/wikipedia_luot_xem/ten_cu_cua_trang.csv, luot_xem_ten_cu.csv
"""
import re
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


def find_jumps(pv: pd.DataFrame, lang: str, limit: float) -> pd.DataFrame:
    """Trang (đã cộng tên cũ) còn bước nhảy > limit: club_id, tháng nhảy, số lần."""
    months = pd.period_range("2015-07", "2026-11", freq="M").strftime("%Y%m")
    x = (pv[pv.ngon_ngu == lang].pivot_table(index="club_id", columns="thang", values="luot_xem", aggfunc="sum")
           .reindex(columns=months).fillna(0))
    rows = []
    for cid, r in zip(x.index, x.values):
        j, t = max(((np.median(r[t:t + 6]) + 10) / (np.median(r[t - 6:t]) + 10), t) for t in range(6, len(r) - 6))
        if j > limit:
            rows.append((cid, lang, months[t], round(j, 1)))
    return pd.DataFrame(rows, columns=["club_id", "ngon_ngu", "thang_nhay", "so_lan"])


def moves_near(lang: str, title: str, month: str) -> list:
    """Tên cũ ghi trong lịch sử trang, trong khoảng 4 tháng trước đến 3 tháng sau bước nhảy."""
    p = pd.Period(month, freq="M")
    d = get(f"https://{lang}.wikipedia.org/w/api.php",
            params={"action": "query", "titles": title, "prop": "revisions", "rvprop": "comment|timestamp",
                    "rvlimit": "max", "rvdir": "newer", "rvstart": f"{p - 4}-01T00:00:00Z",
                    "rvend": f"{p + 3}-28T00:00:00Z", "format": "json"}).json()
    names = []
    for pg in d["query"]["pages"].values():
        for r in pg.get("revisions", []):
            names += re.findall(r"(?:moved page|đã đổi|đã di chuyển(?: trang)?) \[\[(.+?)\]\]", r.get("comment", ""))
            # Trang hiện tại từng là trang chuyển hướng tới tên chỉ khác dấu câu (vd. "Atalanta B.C.") -> cũng là tên cũ
            names += [n for n in re.findall(r"(?:Đổi hướng đến|Redirected page to) \[\[(.+?)\]\]", r.get("comment", ""))
                      if re.sub(r"\W", "", n).lower() == re.sub(r"\W", "", title).lower()]
    return sorted({n.lstrip(":") for n in names} - {title})


def ra_soat():
    doc = lambda f: pd.read_csv(f, dtype={"thang": str})  # noqa: E731
    cu = doc(PV_FILE)
    pv = pd.concat([doc(OUT / "luot_xem_theo_thang.csv"), cu])
    pages = pd.read_csv(OUT / "clb_trang_wikipedia.csv")[["club_id", "ngon_ngu", "trang"]]
    m = pd.read_csv(MAP_FILE)
    log_file = OUT / "ra_soat_buoc_nhay.csv"
    log = pd.read_csv(log_file, dtype={"thang_nhay": str}) if log_file.exists() else pd.DataFrame()
    da_xet = set(zip(log.club_id, log.ngon_ngu, log.thang_nhay)) if len(log) else set()
    j = pd.concat([find_jumps(pv, lang, 4) for lang in ("en", "vi")]).merge(pages, on=["club_id", "ngon_ngu"])
    j = j[[k not in da_xet for k in zip(j.club_id, j.ngon_ngu, j.thang_nhay)]]
    print(f"Cần rà soát {len(j)} bước nhảy: {j.groupby('ngon_ngu').size().to_dict()}")
    co = set(zip(m.ngon_ngu, m.ten_cu))
    for k, r in enumerate(j.itertuples(), 1):
        ten = [t for t in moves_near(r.ngon_ngu, r.trang, r.thang_nhay) if (r.ngon_ngu, t) not in co]
        for t in ten:
            rows = [(r.club_id, r.ngon_ngu, t, th, v) for th, v in pageviews(r.ngon_ngu, t)]
            if rows:        # ghi ngay từng tên để không mất khi bị ngắt
                pd.DataFrame(rows, columns=cu.columns).to_csv(PV_FILE, mode="a", header=False, index=False,
                                                              encoding="utf-8")
            pd.DataFrame([(r.ngon_ngu, r.trang, t, r.club_id)]).to_csv(MAP_FILE, mode="a", header=False,
                                                                      index=False, encoding="utf-8")
            co.add((r.ngon_ngu, t))
        pd.DataFrame([(r.club_id, r.ngon_ngu, r.trang, r.thang_nhay, r.so_lan, "; ".join(ten))],
                     columns=["club_id", "ngon_ngu", "trang", "thang_nhay", "so_lan", "ten_cu_tim_them"]).to_csv(
            log_file, mode="a", header=not log_file.exists(), index=False, encoding="utf-8")
        if k % 20 == 0:
            print(f"  đã rà {k}/{len(j)}")
        time.sleep(0.5)
    print("-> xong rà soát")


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
    ra_soat() if "--ra-soat" in sys.argv else main()
