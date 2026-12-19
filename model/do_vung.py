"""Bước 3.3 + 3.4: KẾT QUẢ CÓ VỮNG KHÔNG?

3.3 ABLATION (bỏ thử từng trụ cột): bỏ 1 trụ cột, gộp lại theo cách đặt trọng số trong config
    (WEIGHT_METHOD), xem điểm dự báo giảm bao nhiêu. Giảm nhiều = trụ cột quan trọng. Tăng lên = trụ cột đang gây nhiễu.
3.4 ĐỘ NHẠY: nhân trọng số mỗi trụ cột với một hệ số trong khoảng 0,8-1,2 (±20%), xem top 10 mùa
    hiện tại thay đổi bao nhiêu.
    (a) đổi lần lượt TỪNG trụ cột +20% / -20%   (b) 1.000 lần đổi NGẪU NHIÊN tất cả cùng lúc.

Chạy: python model/do_vung.py -> outputs/ablation_tru_cot.csv, outputs/do_nhay_trong_so.csv,
                                 outputs/do_nhay_top10.csv
"""
import numpy as np
import pandas as pd

from config import BACKTEST_HORIZON, FIRST_SEASON, LOOKBACK, OUTPUTS, PILLARS, SCORE_SEASON, WEIGHT_METHOD, WEIGHTS
from features import build_panel_full, future_value_growth
from scoring import backtest, data_weights, score, walk_forward_fips, weighted_total

FIRST_LEARN = FIRST_SEASON + LOOKBACK - 1          # 2014
EARLY, LATE = range(2016, 2019), range(2019, 2024)  # 2014-15 chưa có mùa nào để học trọng số -> bỏ
H = BACKTEST_HORIZON
HOC = WEIGHT_METHOD == "hoc_tu_du_lieu"


def ablation(s: pd.DataFrame) -> pd.DataFrame:
    seasons = list(EARLY) + list(LATE)
    variants = {"(đủ trụ cột)": PILLARS} | {f"bỏ {k}": {p: v for p, v in PILLARS.items() if p != k} for k in PILLARS}
    rows = []
    for name, pil in variants.items():
        d = s.assign(_f=walk_forward_fips(s, "future_growth", H, FIRST_LEARN, pil) if HOC
                     else weighted_total(s, {k: 1.0 for k in pil}))
        bt = backtest(d, "future_growth", seasons, ["_f"])
        for lab, rng in [("2016_2018", EARLY), ("2019_2023", LATE)]:
            b = bt[bt.season.isin(rng)]
            rows.append({"phien_ban": name, "giai_doan": lab, "spearman": b.spearman.mean(),
                         "chenh_top_bot_pct": (b.tang_TB_top20_pct - b.tang_TB_bot20_pct).mean()})
    t = pd.DataFrame(rows)
    full = t[t.phien_ban == "(đủ trụ cột)"].set_index("giai_doan").spearman
    t["thay_doi_so_voi_du"] = t.spearman - t.giai_doan.map(full)
    return t


def sensitivity(s: pd.DataFrame, rng=np.random.default_rng(2026)):
    w0 = (pd.Series(data_weights(s, "future_growth", range(FIRST_LEARN, SCORE_SEASON - H + 1))) if HOC
          else pd.Series(1 / len(PILLARS), index=list(PILLARS)))
    now = s[s.season == SCORE_SEASON]
    base = weighted_total(now, w0.to_dict())
    top0 = set(base.nlargest(10).index)

    def run(w):
        f = weighted_total(now, w.to_dict())
        return f.nlargest(10).index, f.corr(base, method="spearman")

    rows = []
    for k in w0.index:
        for m in (0.8, 1.2):
            w = w0.copy(); w[k] *= m
            top, rho = run(w)
            rows.append({"kich_ban": f"{k} x{m}", "giu_trong_top10": len(top0 & set(top)), "spearman_xep_hang": rho})
    one = pd.DataFrame(rows)

    stay = pd.Series(0, index=now.index)
    rnd = []
    for _ in range(1000):
        w = w0 * rng.uniform(0.8, 1.2, len(w0))
        top, rho = run(w)
        stay[list(top)] += 1
        rnd.append((len(top0 & set(top)), rho))
    rnd = pd.DataFrame(rnd, columns=["giu_trong_top10", "spearman_xep_hang"])
    clubs = (now.assign(hang_goc=base.rank(ascending=False).astype(int), pct_lan_vao_top10=stay / 10)
                .sort_values("hang_goc").head(15)[["hang_goc", "club_name", "pct_lan_vao_top10"]])
    return w0, one, rnd, clubs


def main():
    panel, sv = build_panel_full()
    panel["future_growth"] = future_value_growth(panel, sv, H)
    s = score(panel, WEIGHTS)

    print("\n3.3 ABLATION - bỏ thử từng trụ cột (trọng số: " + WEIGHT_METHOD + ", kỳ hạn 2 năm)")
    ab = ablation(s)
    ab.round(3).to_csv(OUTPUTS / "ablation_tru_cot.csv", index=False, encoding="utf-8-sig")
    print(ab.pivot(index="phien_ban", columns="giai_doan", values="thay_doi_so_voi_du").round(3)
            .sort_values("2019_2023").to_string())
    print("  (số âm = bỏ trụ cột đó thì dự báo KÉM đi = trụ cột có ích)")
    print(ab[ab.phien_ban == "(đủ trụ cột)"].round(3).to_string(index=False))

    print(f"\n3.4 ĐỘ NHẠY - trọng số ±20%, mùa {SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}")
    w0, one, rnd, clubs = sensitivity(s)
    print("  Trọng số gốc:", w0.round(3).to_dict())
    print(one.round(3).to_string(index=False))
    print(f"\n  1.000 lần đổi ngẫu nhiên: top 10 giữ trung bình {rnd.giu_trong_top10.mean():.1f}/10 "
          f"(tệ nhất {rnd.giu_trong_top10.min()}/10); tương quan xếp hạng tối thiểu {rnd.spearman_xep_hang.min():.3f}")
    print(clubs.to_string(index=False))
    one.round(3).to_csv(OUTPUTS / "do_nhay_trong_so.csv", index=False, encoding="utf-8-sig")
    clubs.to_csv(OUTPUTS / "do_nhay_top10.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
