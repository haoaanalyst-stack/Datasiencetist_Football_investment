"""Bước 2.1: chỉ số THƯƠNG HIỆU từ lượt xem Wikipedia (tiếng Anh + tiếng Việt, chốt 17/12/2026).

Dữ liệu gốc: data/raw/nguon_goc/wikipedia_luot_xem/ (tải bằng scripts/tai_wikipedia_luot_xem.py).

Vì sao 2 ngôn ngữ này:
  * Tiếng Anh: ngôn ngữ chung của người hâm mộ toàn cầu -> đo độ nổi tiếng quốc tế.
  * Tiếng Việt: sức hút ở thị trường Việt Nam / châu Á (nơi nhà đầu tư của dự án ở).
  * Người hâm mộ TRONG NƯỚC của CLB đã được đo bằng khán giả sân nhà (trụ cột Người hâm mộ),
    nên không cần thêm trang tiếng bản địa.

Mùa s = các tháng 07/s đến 06/s+1 -> có đủ trước ngày chốt 30/6 năm s+1 (không nhìn trước).
API chỉ có dữ liệu từ 07/2015 -> mùa 2012/13–2014/15 để trống (khi chấm điểm = 50 điểm).
CLB không có trang tiếng Việt = 0 lượt xem tiếng Việt (không ai tìm đọc), không phải ô trống.
Trang đổi tên: API chỉ đếm theo tên hiện tại -> cộng thêm lượt xem dưới các tên cũ (đã xác nhận bằng nhật ký
đổi tên của Wikipedia). Còn sót (trang tiếng Anh thiếu tháng, hoặc < MIN_EN_VIEWS) -> để trống mùa đó.

Chỉ số:
  wiki_log_views_en   quy mô thương hiệu toàn cầu: log(1 + lượt xem tiếng Anh cả mùa)
  wiki_views_growth   đà tăng: log(lượt xem tiếng Anh mùa s / mùa s-2)
  wiki_log_views_vi   sức hút tại Việt Nam: log(1 + lượt xem tiếng Việt cả mùa)
"""
import numpy as np
import pandas as pd

from config import ROOT

SRC = ROOT / "data" / "raw" / "nguon_goc" / "wikipedia_luot_xem"
FIRST_PV_SEASON = 2015          # mùa đầu tiên có đủ 12 tháng lượt xem (07/2015 - 06/2016)
LAST_PV_MONTH = "202611"
MIN_EN_VIEWS = 5000           # lượt xem tiếng Anh / mùa tối thiểu để tin được (~14 lượt/ngày)


def season_views(lang: str) -> pd.DataFrame:
    pv = pd.read_csv(SRC / "luot_xem_theo_thang.csv", dtype={"thang": str})
    cu = SRC / "luot_xem_ten_cu.csv"          # lượt xem dưới TÊN CŨ của trang (scripts/tai_wikipedia_ten_cu.py)
    if cu.exists():
        pv = pd.concat([pv, pd.read_csv(cu, dtype={"thang": str}).rename(columns={"ten_cu": "trang"})])
    pv = pv[pv.ngon_ngu == lang].groupby(["club_id", "thang"], as_index=False).luot_xem.sum()
    y, m = pv.thang.str[:4].astype(int), pv.thang.str[4:6].astype(int)
    pv = pv.assign(season=np.where(m >= 7, y, y - 1))
    g = pv[pv.luot_xem > 0].groupby(["club_id", "season"]).luot_xem
    return pd.DataFrame({f"views_{lang}": g.sum(), f"months_{lang}": g.size()}).reset_index()


def brand_features(panel: pd.DataFrame) -> pd.DataFrame:
    pages = pd.read_csv(SRC / "clb_trang_wikipedia.csv")
    co_trang = {l: set(pages[pages.ngon_ngu == l].club_id) for l in ("en", "vi")}
    d = panel[["club_id", "season"]].copy()
    last_full = int(LAST_PV_MONTH[:4]) - (1 if int(LAST_PV_MONTH[4:]) < 6 else 0) - 1   # mùa cuối đủ 12 tháng
    co_du_lieu = d.season.between(FIRST_PV_SEASON, last_full)
    for lang in ("en", "vi"):
        d = d.merge(season_views(lang), on=["club_id", "season"], how="left")
        c = f"views_{lang}"
        # Mùa có dữ liệu: không có lượt xem nào -> 0. Riêng tiếng Anh: CLB không tìm được trang -> để trống.
        d.loc[co_du_lieu, c] = d.loc[co_du_lieu, c].fillna(0)
        if lang == "en":
            d.loc[~d.club_id.isin(co_trang["en"]), c] = np.nan
            # Trang tiếng Anh có ít hơn 12 tháng có lượt xem trong mùa = trang ĐỔI TÊN sau đó (API chỉ đếm theo
            # tên hiện tại, vd. Palermo FC trước 2019 tên khác) -> lượt xem bị thiếu, để trống thay vì ghi ~0
            d.loc[co_du_lieu & (d.months_en.fillna(0) < 12), c] = np.nan
            # Tên cũ thành trang CHUYỂN HƯỚNG chỉ còn vài lượt xem lạc (vd. KSC Lokeren 56 lượt/năm). Một CLB hạng
            # nhất châu Âu luôn có hàng chục nghìn lượt/năm -> dưới MIN_EN_VIEWS coi là lỗi đổi tên, để trống.
            # Dùng ngưỡng tuyệt đối (không dùng số liệu các mùa sau) để không nhìn trước.
            d.loc[d[c] < MIN_EN_VIEWS, c] = np.nan
        d.loc[~co_du_lieu, c] = np.nan
    d["wiki_log_views_en"] = np.log1p(d.views_en)
    d["wiki_log_views_vi"] = np.log1p(d.views_vi)
    prev = d[["club_id", "season", "views_en"]].assign(season=lambda x: x.season + 2)
    d = d.merge(prev.rename(columns={"views_en": "_en_prev2"}), on=["club_id", "season"], how="left")
    d["wiki_views_growth"] = np.log((d.views_en + 1) / (d._en_prev2 + 1))
    return d[["club_id", "season", "views_en", "views_vi", "wiki_log_views_en", "wiki_views_growth",
              "wiki_log_views_vi"]]
