"""Mô hình theo KỲ HẠN ĐẦU TƯ: đầu tư h năm thì CLB nào hợp nhất?

Ý tưởng: mỗi kỳ hạn coi trọng những yếu tố khác nhau (ngắn hạn: phong độ; dài hạn: tài sản
cầu thủ, người hâm mộ...). Thay vì tự đặt trọng số, mô hình HỌC từ lịch sử:

  Với mọi CLB x mùa s trong quá khứ:
     đầu vào  = điểm 7 trụ cột ở mùa s (0-100)
     kết quả  = giá trị đội hình thay đổi bao nhiêu sau h mùa (log)
  -> hồi quy phân vị (quantile regression):
     * phân vị 50% ("trung bình")  -> dùng để XẾP HẠNG CLB
     * phân vị 10% ("kịch bản xấu") -> dùng để chọn danh sách AN TOÀN

QUAN TRỌNG: kiểm chứng cho thấy con số % mà hồi quy dự báo cho từng CLB bị lạc quan quá mức
(top 10 dự báo +63% sau 3 năm, thực tế ~ -5%), nhưng THỨ TỰ xếp hạng thì đúng hướng.
Vì vậy kết quả trả về là thứ hạng + "các CLB cùng nhóm hạng trong quá khứ thực tế ra sao"
(hiệu chỉnh bằng lịch sử), không phải con số dự báo riêng cho từng CLB.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import QuantileRegressor

from config import PILLARS, SCORE_SEASON, WEIGHTS
from features import future_value_growth
from scoring import score

FIRST_TRAIN_SEASON = 2013     # mùa đầu tiên có đủ chỉ số (cần 1 mùa trước để tính xu hướng)
MIN_TRAIN_SEASONS = 3
QUANTILES = {"xau": 0.10, "trung_binh": 0.50}
FEATURES = list(PILLARS)

# Kỳ hạn dài nhất: dữ liệu Transfermarkt dừng ở mùa 2025/26, nên với h > 5 năm không còn mùa nào
# để KIỂM CHỨNG mô hình (chỉ học được mà không thử lại được) -> không cho chọn.
MAX_HORIZON = 5

# Nhóm theo thứ hạng phần trăm của CLB trong mùa (0 = tốt nhất)
GROUP_EDGES = [0, 0.2, 0.5, 0.8, 1.0001]
GROUP_NAMES = ["A. Top 20%", "B. 20-50%", "C. 50-80%", "D. 20% cuối"]


def prepare(panel: pd.DataFrame, sv: pd.DataFrame, h: int) -> pd.DataFrame:
    d = score(panel, WEIGHTS)
    d["target"] = future_value_growth(d, sv, h)
    d[FEATURES] = d[FEATURES].fillna(50.0) / 100.0      # trụ cột thiếu -> mức trung bình
    return d


def _fit(train: pd.DataFrame, q: float) -> QuantileRegressor:
    m = QuantileRegressor(quantile=q, alpha=0.001, solver="highs")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m.fit(train[FEATURES], train["target"])
    return m


def _group(rank_pct: pd.Series) -> pd.Series:
    return pd.cut(rank_pct, GROUP_EDGES, labels=GROUP_NAMES, right=True)


def evaluate(d: pd.DataFrame, h: int):
    """Kiểm chứng "đi tới": để dự báo mùa t, chỉ học từ các mùa s mà kết quả h năm sau đã biết
    trước mùa t (s <= t - h). Trả về (chỉ số theo mùa, bảng dự báo ngoài mẫu từng CLB)."""
    rows, preds = [], []
    for t in range(FIRST_TRAIN_SEASON + MIN_TRAIN_SEASONS - 1 + h, SCORE_SEASON - h + 1):
        train = d[d.season.between(FIRST_TRAIN_SEASON, t - h) & d.target.notna()]
        test = d[(d.season == t) & d.target.notna()].copy()
        if train.season.nunique() < MIN_TRAIN_SEASONS or len(test) < 20:
            continue
        for name, q in QUANTILES.items():
            test[f"du_bao_{name}"] = _fit(train, q).predict(test[FEATURES])
        test["rank_pct"] = test.du_bao_trung_binh.rank(ascending=False, pct=True)
        preds.append(test[["club_id", "club_name", "season", "target", "rank_pct",
                           "du_bao_trung_binh", "du_bao_xau"]])
        top = test.target[test.rank_pct <= 0.2]
        rows.append({
            "ky_han_nam": h, "mua_kiem_tra": t, "so_mua_hoc": train.season.nunique(), "n": len(test),
            "spearman_mo_hinh": test.du_bao_trung_binh.corr(test.target, method="spearman"),
            "spearman_FIPS_deu": test.FIPS.corr(test.target, method="spearman"),
            "tang_TB_top20_pct": (np.exp(top.median()) - 1) * 100,
            "tang_TB_ca_nhom_pct": (np.exp(test.target.median()) - 1) * 100,
        })
    return pd.DataFrame(rows), (pd.concat(preds, ignore_index=True) if preds else pd.DataFrame())


def group_history(oos: pd.DataFrame) -> pd.DataFrame:
    """Trong quá khứ, CLB ở từng nhóm hạng thực tế thay đổi giá trị ra sao (đơn vị %)."""
    o = oos.copy()
    o["nhom"] = _group(o.rank_pct)
    g = o.groupby("nhom", observed=True).target
    pct = lambda x: (np.exp(x) - 1) * 100
    return pd.DataFrame({
        "so_truong_hop": g.size(),
        "xau_10pct": pct(g.quantile(0.10)),
        "trung_vi": pct(g.median()),
        "tot_90pct": pct(g.quantile(0.90)),
        "ty_le_tang_gia": g.apply(lambda s: (s > 0).mean() * 100),
        "ty_le_mat_nua_gia_tri": g.apply(lambda s: (s < np.log(0.5)).mean() * 100),
    }).round(0)


def safe_check(oos: pd.DataFrame) -> dict:
    """Trong nhóm A, chọn theo kịch bản xấu (phân vị 10%) có thật sự giảm rủi ro không?"""
    a = oos[oos.rank_pct <= 0.2].copy()
    hi = a.groupby("season").du_bao_xau.rank(pct=True) > 0.5
    pct = lambda x: (np.exp(x) - 1) * 100
    return {"an_toan_xau": pct(a.target[hi].quantile(0.1)), "an_toan_tv": pct(a.target[hi].median()),
            "con_lai_xau": pct(a.target[~hi].quantile(0.1)), "con_lai_tv": pct(a.target[~hi].median())}


def fit_and_predict(d: pd.DataFrame, h: int):
    """Học trên mọi mùa đã có kết quả h năm sau, xếp hạng các CLB của mùa hiện tại."""
    train = d[(d.season >= FIRST_TRAIN_SEASON) & d.target.notna()]
    now = d[d.season == SCORE_SEASON].copy()
    coefs = {}
    for name, q in QUANTILES.items():
        m = _fit(train, q)
        now[f"du_bao_{name}"] = m.predict(now[FEATURES])
        coefs[name] = dict(zip(FEATURES, m.coef_))
    now["rank_pct"] = now.du_bao_trung_binh.rank(ascending=False, pct=True)
    now["nhom"] = _group(now.rank_pct)
    now["diem_phu_hop"] = (1 - now.rank_pct) * 100 + 100 / len(now)   # 0-100, 100 = hợp nhất
    info = {"mua_hoc": (train.season.min(), train.season.max()), "so_quan_sat": len(train),
            "he_so": coefs}
    return now, info
