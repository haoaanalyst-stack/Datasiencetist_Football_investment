"""Bước 3.1: CHẤM LẠI các trụ cột với bộ chỉ số mới (bản 2) và so với bản 1.

So trên CÙNG một bảng dữ liệu, cùng cách chấm (thứ hạng % trong mùa, trọng số bằng nhau),
chỉ khác bộ chỉ số. Thước đo: Spearman giữa điểm FIPS mùa s và mức tăng giá trị đội hình 2 mùa sau,
chênh lệch tăng giá trị giữa nhóm 20% điểm cao nhất và 20% thấp nhất.

Lưu ý công bằng: chỉ số bản 2 được chọn bằng dữ liệu 2013-2018, nên ở giai đoạn học bản 2 có lợi thế
"tự chọn". So sánh CÔNG BẰNG là giai đoạn THỬ 2019-2023.

Chạy: python model/so_sanh_ban_diem.py  -> outputs/so_sanh_ban_diem.csv, outputs/fips_ban2_xep_hang_<mùa>.csv
"""
import numpy as np
import pandas as pd

from config import BACKTEST_HORIZON, OUTPUTS, PILLARS, PILLARS_V1, SCORE_SEASON
from features import build_panel_full, future_value_growth
from scoring import backtest, score

TRAIN = range(2014, 2019)
TEST = range(2019, 2024)


def main():
    panel, sv = build_panel_full()
    panel["future_growth"] = future_value_growth(panel, sv, BACKTEST_HORIZON)
    v1 = score(panel, {k: 1.0 for k in PILLARS_V1}, PILLARS_V1)
    v2 = score(panel, {k: 1.0 for k in PILLARS}, PILLARS)
    seasons = list(TRAIN) + list(TEST)
    bt = pd.concat([
        backtest(v1.rename(columns={"FIPS": "FIPS_ban1"}), "future_growth", seasons, ["FIPS_ban1"]),
        backtest(v2.rename(columns={"FIPS": "FIPS_ban2"}), "future_growth", seasons, ["FIPS_ban2"] + list(PILLARS)),
    ])
    bt["giai_doan"] = np.where(bt.season.isin(TRAIN), "1_hoc_2014_2018", "2_thu_2019_2023")
    summ = (bt.groupby(["diem", "giai_doan"])
              .agg(spearman=("spearman", "mean"), mua_duong=("spearman", lambda x: (x > 0).sum()),
                   tang_top20_pct=("tang_TB_top20_pct", "mean"), tang_bot20_pct=("tang_TB_bot20_pct", "mean"),
                   top20_hon_trung_vi_pct=("ty_le_top20_hon_trung_vi", "mean"))
              .round(3).reset_index())
    summ["chenh_top_bot_pct"] = (summ.tang_top20_pct - summ.tang_bot20_pct).round(1)
    summ.to_csv(OUTPUTS / "so_sanh_ban_diem.csv", index=False, encoding="utf-8-sig")
    print("\nSO SÁNH BẢN 1 vs BẢN 2 (mục tiêu: tăng giá trị đội hình 2 mùa sau)")
    print(summ.to_string(index=False))

    # Thứ hạng mùa hiện tại: bản 2, kèm hạng bản 1 để thấy ai lên / xuống
    now = v2[v2.season == SCORE_SEASON].copy()
    now["hang_ban2"] = now.FIPS.rank(ascending=False).astype(int)
    now["hang_ban1"] = now.club_id.map(v1[v1.season == SCORE_SEASON].set_index("club_id").FIPS
                                       .rank(ascending=False)).astype(int)
    now["thay_doi_hang"] = now.hang_ban1 - now.hang_ban2
    now["gia_tri_doi_hinh_tr_eur"] = (now.squad_value / 1e6).round(1)
    out = now.sort_values("hang_ban2")[["hang_ban2", "hang_ban1", "thay_doi_hang", "club_name", "league_name",
                                         "gia_tri_doi_hinh_tr_eur", "FIPS"] + list(PILLARS)].round(1)
    out.to_csv(OUTPUTS / f"fips_ban2_xep_hang_{SCORE_SEASON}.csv", index=False, encoding="utf-8-sig")
    print(f"\nTOP 15 bản 2 mùa {SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}:")
    print(out.head(15)[["hang_ban2", "hang_ban1", "club_name", "gia_tri_doi_hinh_tr_eur", "FIPS"]].to_string(index=False))
    top10_1 = set(out.nsmallest(10, "hang_ban1").club_name)
    top10_2 = set(out.head(10).club_name)
    print(f"\nTop 10 giữ nguyên {len(top10_1 & top10_2)}/10. Rời top 10: {sorted(top10_1 - top10_2)}. "
          f"Vào top 10: {sorted(top10_2 - top10_1)}")


if __name__ == "__main__":
    main()
