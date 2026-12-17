"""Bước 2.1 (phần tải dữ liệu): lượt xem trang Wikipedia của mọi CLB, theo tháng.

Chạy:  python scripts/tai_wikipedia_luot_xem.py --chi-uu-tien   (chỉ tiếng Anh + tiếng Việt: cách mô hình dùng)
       python scripts/tai_wikipedia_luot_xem.py                (thêm 10 ngôn ngữ khác, ~6 giờ vì Wikipedia giới hạn tốc độ)
Chạy lại bao nhiêu lần cũng được: trang nào đã tải sẽ được bỏ qua.

Cách làm:
  1. Wikidata: tìm trang Wikipedia của từng CLB bằng MÃ TRANSFERMARKT (thuộc tính P7223),
     nên không phải đoán tên CLB.
  2. Wikimedia Pageviews API: lượt xem theo tháng từ 07/2015 (mốc sớm nhất API có),
     chỉ tính người thật (agent = user), không tính bot.
Mô hình dùng tiếng Anh (độ nổi tiếng toàn cầu) + tiếng Việt (sức hút ở Việt Nam / châu Á).
Người hâm mộ trong nước của CLB đã được đo bằng lượng khán giả (trụ cột Người hâm mộ).
Một số trang tiếng bản địa đã tải trước khi đổi quyết định được giữ lại để đối chiếu.

Kết quả (bản gốc, không sửa tay) trong data/raw/nguon_goc/wikipedia_luot_xem/:
  clb_trang_wikipedia.csv   club_id -> mã Wikidata, ngôn ngữ, tên trang
  luot_xem_theo_thang.csv   club_id, ngôn ngữ, tháng, lượt xem
"""
import sys
import time
from datetime import date
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "nguon_goc" / "wikipedia_luot_xem"
LANGS = ["en", "vi", "es", "it", "de", "fr", "nl", "pt", "tr", "el", "da"]
DUNG = ["en", "vi"]   # ngôn ngữ mô hình dùng (đã chốt 17/12/2026: tiếng Anh + tiếng Việt)
START, END = "2015070100", "2026113000"
# CLB mà Wikidata chưa gắn mã Transfermarkt (P7223): ghép tay theo mã Wikidata
MANUAL_QID = {167: "Q15755",      # FC Augsburg
              566: "Q646079",     # Beerschot AC (giải thể 2013)
              20100: "Q742329",   # FC Vestsjælland
              68608: "Q216510"}   # CF Os Belenenses
# RAEC Mons (id 1411) chỉ đá đến 2013/14, trước khi có dữ liệu lượt xem -> bỏ qua
CACHE = OUT / "_dang_tai.csv"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (compatible; student data-analysis project)"


def get(url, **kw):
    """Tải có kiên nhẫn: bị chặn vì gửi nhanh (429) thì chờ lâu dần rồi thử lại."""
    for lan in range(8):
        try:
            r = S.get(url, timeout=60, **kw)
            if r.status_code == 429 or r.status_code >= 500:
                cho = int(r.headers.get("Retry-After", 0) or 0) or min(15 * 2 ** lan, 300)
                print(f"    máy chủ báo {r.status_code}, chờ {cho} giây...")
                time.sleep(cho)
                continue
            return r
        except requests.RequestException:
            time.sleep(10 * (lan + 1))
    raise RuntimeError(f"Không tải được: {url}")


def wikidata_items(tm_ids):
    """Mã Transfermarkt -> mã Wikidata (Q...)."""
    rows = []
    for i in range(0, len(tm_ids), 150):
        vals = " ".join(f'"{x}"' for x in tm_ids[i:i + 150])
        q = f"SELECT ?item ?tm WHERE {{ VALUES ?tm {{ {vals} }} ?item wdt:P7223 ?tm . }}"
        r = get("https://query.wikidata.org/sparql", params={"query": q, "format": "json"})
        for b in r.json()["results"]["bindings"]:
            rows.append((int(b["tm"]["value"]), b["item"]["value"].rsplit("/", 1)[1]))
    d = pd.DataFrame(rows, columns=["club_id", "qid"])
    # Một mã Transfermarkt đôi khi gắn với 2 mục Wikidata (đội nam + đội nữ, CLB + công ty): giữ mục có nhiều trang nhất (xử lý ở bước sau)
    return d


def sitelinks(qids):
    rows = []
    for i in range(0, len(qids), 50):
        r = get("https://www.wikidata.org/w/api.php",
                params={"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]),
                        "props": "sitelinks", "format": "json"})
        for qid, ent in r.json()["entities"].items():
            for lang in LANGS:
                sl = ent.get("sitelinks", {}).get(f"{lang}wiki")
                if sl:
                    rows.append((qid, lang, sl["title"]))
    return pd.DataFrame(rows, columns=["qid", "ngon_ngu", "trang"])


def pageviews(lang, title):
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
           f"{lang}.wikipedia/all-access/user/{quote(title.replace(' ', '_'), safe='')}/monthly/{START}/{END}")
    r = get(url)
    if r.status_code == 404:
        return []
    return [(it["timestamp"][:6], it["views"]) for it in r.json().get("items", [])]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(ROOT / "data" / "processed" / "club_season_panel.csv",
                        usecols=["club_id", "club_name", "competition_id"])
    clubs = panel.drop_duplicates("club_id")[["club_id", "club_name"]]

    map_file = OUT / "clb_trang_wikipedia.csv"
    if map_file.exists() and "vi" in set(pd.read_csv(map_file).ngon_ngu):
        m = pd.read_csv(map_file)
    else:
        items = wikidata_items([str(x) for x in clubs.club_id]).assign(cach_ghep="Wikidata P7223")
        items = items[~items.club_id.isin(MANUAL_QID)]
        items = pd.concat([items, pd.DataFrame({"club_id": list(MANUAL_QID), "qid": list(MANUAL_QID.values()),
                                                "cach_ghep": "ghép tay"})])
        links = sitelinks(sorted(items.qid.unique()))
        m = items.merge(links, on="qid")
        best = (m.groupby(["club_id", "qid"]).size().rename("n").reset_index()
                 .sort_values("n").drop_duplicates("club_id", keep="last"))
        m = clubs.merge(m.merge(best[["club_id", "qid"]], on=["club_id", "qid"]), on="club_id", how="left")
        m.to_csv(map_file, index=False, encoding="utf-8-sig")
    thieu = m[m.qid.isna()]
    print(f"Wikidata: {len(clubs) - len(thieu)}/{len(clubs)} CLB có trang; thiếu: {thieu.club_name.tolist()}")

    # Tải tiếng Anh + tiếng Việt trước, các ngôn ngữ khác sau
    todo = m.dropna(subset=["trang"]).copy()
    todo["uu_tien"] = (~todo.ngon_ngu.isin(DUNG)).astype(int)
    todo = todo.sort_values(["uu_tien", "club_id"])
    if "--chi-uu-tien" in sys.argv:
        todo = todo[todo.uu_tien == 0]
    final = OUT / "luot_xem_theo_thang.csv"
    cu = [pd.read_csv(f, dtype={"thang": str}, on_bad_lines="skip") for f in (final, CACHE) if f.exists()]
    done = set().union(*[set(zip(c.club_id, c.ngon_ngu)) for c in cu]) if cu else set()
    print(f"Cần tải {len(todo)} trang ({(todo.uu_tien == 0).sum()} ưu tiên), đã có {len(done)}")
    for k, r in enumerate(todo.itertuples(), 1):
        if (r.club_id, r.ngon_ngu) in done:
            continue
        rows = [(r.club_id, r.ngon_ngu, r.trang, t, v) for t, v in pageviews(r.ngon_ngu, r.trang)] \
            or [(r.club_id, r.ngon_ngu, r.trang, "", 0)]      # trang không có lượt xem: ghi 1 dòng trống để khỏi tải lại
        pd.DataFrame(rows, columns=["club_id", "ngon_ngu", "trang", "thang", "luot_xem"]).to_csv(
            CACHE, mode="a", header=not CACHE.exists(), index=False, encoding="utf-8")
        if k % 100 == 0:
            print(f"  đã tải {k}/{len(todo)} trang")
        time.sleep(0.4)

    pv = pd.concat([pd.read_csv(f, dtype={"thang": str}, on_bad_lines="skip") for f in (final, CACHE) if f.exists()])
    pv = pv[pv.thang.notna() & (pv.thang != "")].drop_duplicates(["club_id", "ngon_ngu", "thang"])
    pv.to_csv(final, index=False, encoding="utf-8-sig")
    if CACHE.exists():
        CACHE.unlink()
    (OUT / "README.md").write_text(
        f"# Lượt xem Wikipedia của CLB\n\nTải ngày {date.today():%d/%m/%Y} bằng `scripts/tai_wikipedia_luot_xem.py`.\n\n"
        "- Trang của CLB: Wikidata, ghép bằng mã Transfermarkt (P7223); 4 CLB thiếu mã được ghép tay "
        "(xem cột cach_ghep): https://query.wikidata.org/\n"
        "- Lượt xem: Wikimedia Pageviews API, theo tháng, chỉ người dùng thật (agent=user):\n"
        "  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{ngôn ngữ}.wikipedia/all-access/user/{trang}/monthly/...`\n"
        f"- Khoảng thời gian: 07/2015 – 11/2026. Ngôn ngữ: {', '.join(LANGS)}.\n"
        "- Giới hạn: chỉ đếm lượt xem vào tên trang HIỆN TẠI; nếu trang từng đổi tên, lượt xem dưới tên cũ không được tính.\n",
        encoding="utf-8")
    print(f"-> {len(pv):,} dòng lượt xem, {pv.club_id.nunique()} CLB, {pv.groupby(['club_id', 'ngon_ngu']).ngroups} trang")


if __name__ == "__main__":
    main()
