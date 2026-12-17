"""Bước 3.2: SO SÁNH 4 CÁCH ĐẶT TRỌNG SỐ cho các trụ cột.

  1. Bằng nhau      mọi trụ cột nặng như nhau (đơn giản, không cần dữ liệu)
  2. Entropy        trụ cột nào phân biệt các CLB rõ hơn (điểm phân tán hơn) thì nặng hơn.
                    Chỉ nhìn chính điểm số, không nhìn kết quả tương lai.
  3. Học từ dữ liệu trụ cột nào dự báo tốt tăng giá trị 2 mùa sau (Spearman) thì nặng hơn;
                    trụ cột dự báo ngược -> 0. Dùng chung bộ trọng số này cho mọi kỳ hạn.
  4. Theo kỳ hạn    như (3) nhưng học RIÊNG cho từng kỳ hạn 1, 2, 3 năm
                    (đầu tư 1 năm có thể cần trụ cột khác với đầu tư 3 năm).

KHÔNG NHÌN TRƯỚC (walk-forward): để chấm mùa t với kỳ hạn h, trọng số chỉ được học từ các mùa
<= t - h, tức là những mùa mà kết quả tăng giá trị ĐÃ BIẾT vào thời điểm mùa t.
Kiểm tra trên các mùa 2019 trở đi.

Chạy: python model/trong_so.py  -> outputs/so_sanh_trong_so.csv, outputs/trong_so_hien_tai.csv
"""
import numpy as np
import pandas as pd

from config import OUTPUTS, PILLARS, SCORE_SEASON
from features import build_panel_full, future_value_growth
from scoring import data_weights, score, weighted_total

FIRST_LEARN = 2014          # mùa đầu tiên đủ 3 mùa lịch sử cho các chỉ số cuộn
FIRST_TEST = 2019
HORIZONS = (1, 2, 3)
P = list(PILLARS)


def entropy_weights(d: pd.DataFrame) -> pd.Series:
    """Phương pháp trọng số Entropy (Shannon): trụ cột càng 'đều đều' giữa các CLB càng ít thông tin."""
    x = d[P].fillna(50).clip(lower=1e-9)
    p = x / x.sum()
    e = -(p * np.log(p)).sum() / np.log(len(x))
    dj = 1 - e
    return dj / dj.sum()


def ic_weights(d: pd.DataFrame, target: str) -> pd.Series:
    """= scoring.data_weights (cách 3/4): tỷ lệ với Spearman trung bình theo mùa, âm -> 0."""
    return pd.Series(data_weights(d, target, d.season.unique()))


def evaluate(s: pd.DataFrame):
    rows, wrows = [], []
    for h in HORIZONS:
        tgt = f"g{h}"
        for t in range(FIRST_TEST, SCORE_SEASON - h + 1):
            hist = s[s.season.between(FIRST_LEARN, t - h)]          # kết quả đã biết tại mùa t
            w = {
                "1_bang_nhau": pd.Series(1 / len(P), index=P),
                "2_entropy": entropy_weights(s[s.season.between(FIRST_LEARN, t)]),
                # kết quả 2 năm đã biết với các mùa <= t-2
                "3_hoc_tu_du_lieu": ic_weights(s[s.season.between(FIRST_LEARN, t - 2)], "g2"),
                "4_theo_ky_han": ic_weights(hist, tgt),
            }
            d = s[(s.season == t) & s[tgt].notna()]
            for name, ww in w.items():
                f = weighted_total(d, ww.to_dict())
                q = f.rank(pct=True)
                top, bot = d[tgt][q > 0.8], d[tgt][q <= 0.2]
                rows.append({"ky_han": h, "season": t, "cach": name, "n": len(d),
                             "spearman": f.corr(d[tgt], method="spearman"),
                             "chenh_top_bot_pct": (np.exp(top.mean()) - np.exp(bot.mean())) * 100})
                wrows.append({"ky_han": h, "season": t, "cach": name, **ww.round(3).to_dict()})
    return pd.DataFrame(rows), pd.DataFrame(wrows)


def main():
    panel, sv = build_panel_full()
    for h in HORIZONS:
        panel[f"g{h}"] = future_value_growth(panel, sv, h)
    s = score(panel, {k: 1.0 for k in P})
    res, wts = evaluate(s)

    eq = res[res.cach == "1_bang_nhau"].set_index(["ky_han", "season"]).spearman
    res["hon_bang_nhau"] = res.spearman.values > eq.reindex(list(zip(res.ky_han, res.season))).values
    summ = (res.groupby(["ky_han", "cach"])
               .agg(so_mua_thu=("season", "count"), spearman=("spearman", "mean"),
                    chenh_top_bot_pct=("chenh_top_bot_pct", "mean"),
                    so_mua_hon_bang_nhau=("hon_bang_nhau", "sum"))
               .round(3).reset_index())
    summ.to_csv(OUTPUTS / "so_sanh_trong_so.csv", index=False, encoding="utf-8-sig")
    tb = summ.groupby("cach")[["spearman", "chenh_top_bot_pct"]].mean().round(3)
    print("\nSO SÁNH 4 CÁCH ĐẶT TRỌNG SỐ (giai đoạn thử, từ mùa 2019, không nhìn trước)")
    print(summ.to_string(index=False))
    print("\nTrung bình 3 kỳ hạn:\n" + tb.to_string())

    # Trọng số sẽ dùng cho mùa hiện tại: học từ MỌI mùa đã biết kết quả
    now = []
    for h in HORIZONS:
        hist = s[s.season.between(FIRST_LEARN, SCORE_SEASON - h)]
        now.append(ic_weights(hist, f"g{h}").rename(f"theo_ky_han_{h}_nam"))
    now.append(ic_weights(s[s.season.between(FIRST_LEARN, SCORE_SEASON - 2)], "g2").rename("hoc_tu_du_lieu"))
    now.append(entropy_weights(s[s.season.between(FIRST_LEARN, SCORE_SEASON)]).rename("entropy"))
    now.append(pd.Series(1 / len(P), index=P, name="bang_nhau"))
    now = pd.concat(now, axis=1).round(3)
    now.index = [f"{k} ({PILLARS[k]['ten']})" for k in now.index]
    now.to_csv(OUTPUTS / "trong_so_hien_tai.csv", encoding="utf-8-sig")
    print("\nTrọng số nếu dùng cho mùa hiện tại:\n" + now.to_string())


if __name__ == "__main__":
    main()
