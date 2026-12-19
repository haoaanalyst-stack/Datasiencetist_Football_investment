"""Bước 1.4: tạo TỪ ĐIỂN BIẾN cho mọi cột dữ liệu của mô hình.

Chạy:  python scripts/tao_tu_dien_bien.py      (chạy SAU python model/run_model.py)
Kết quả: data/TU_DIEN_BIEN.md

Phần chữ (ý nghĩa, công thức, nguồn) viết tay trong bảng MO_TA bên dưới.
Phần số (tỷ lệ trống, giá trị nhỏ nhất / trung vị / lớn nhất) tính tự động từ dữ liệu thật,
nên mỗi lần dữ liệu đổi chỉ cần chạy lại là từ điển cập nhật theo.
Thêm chỉ số mới vào mô hình mà quên mô tả ở đây -> script sẽ báo.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "model"))
from config import PILLARS, RISK_LAYER, SCORE_SEASON, VALUATION_LAYER  # noqa: E402  (config cũng bật in tiếng Việt)
from tier2 import PILLARS_T2  # noqa: E402

TM = "Transfermarkt"
# cột: (nhóm, ý nghĩa, công thức / cách tính, nguồn)
MO_TA = {
    # ---- Khoá và mô tả ----
    "club_id": ("Khoá", "Mã CLB", "Mã số của Transfermarkt, dùng để ghép mọi bảng", TM),
    "season": ("Khoá", "Mùa giải (năm bắt đầu)", "2025 = mùa 2025/26. Ngày chốt: 30/6 năm sau (riêng 2019/20: 31/8/2020)", TM),
    "club_name": ("Khoá", "Tên CLB", "", TM),
    "competition_id": ("Khoá", "Mã giải VĐQG", "GB1 = Premier League, ES1 = La Liga...", TM),
    "league_name": ("Khoá", "Tên giải VĐQG", "", "config.py"),
    # ---- Thành tích ----
    "games": ("Thành tích", "Số trận ở giải VĐQG trong mùa", "Đếm trận", TM),
    "points": ("Thành tích", "Tổng điểm", "Thắng 3, hoà 1, thua 0", TM),
    "gd": ("Thành tích", "Hiệu số bàn thắng", "Bàn thắng − bàn thua", TM),
    "gf": ("Thành tích", "Số bàn thắng", "", TM),
    "ppg": ("Thành tích", "Điểm trung bình mỗi trận", "points / games", TM),
    "rank": ("Thành tích", "Thứ hạng cuối mùa (1 = vô địch)", "Xếp theo điểm, hiệu số, bàn thắng (tự tính từ kết quả trận)", TM),
    "n_clubs": ("Thành tích", "Số đội trong giải mùa đó", "", TM),
    "league_rank_pct": ("Thành tích", "Vị trí quy đổi 0–1 (1 = vô địch, 0 = bét bảng)", "1 − (rank − 1) / (n_clubs − 1)", TM),
    "bottom3": ("Thành tích", "Có nằm trong 3 đội cuối bảng không (1/0)", "rank > n_clubs − 3", TM),
    "ppg_prev3_mean": ("Thành tích", "Điểm/trận trung bình 3 mùa TRƯỚC", "Trung bình ppg mùa s−3 … s−1", TM),
    "ppg_trend": ("Thành tích", "Phong độ đang lên hay xuống", "ppg − ppg_prev3_mean", TM),
    "euro_games": ("Thành tích", "Số trận cúp châu Âu trong mùa", "Champions League, Europa League, Conference League", TM),
    "euro_games_3y": ("Thành tích", "Số trận cúp châu Âu 3 mùa gần nhất", "Tổng euro_games mùa s−2 … s", TM),
    "ppg_volatility": ("Rủi ro", "Độ biến động phong độ", "Độ lệch chuẩn ppg 5 mùa gần nhất (cần ≥ 3 mùa)", TM),
    "relegation_scares_3y": ("Giải đấu", "Số mùa nằm nhóm 3 đội cuối (hoặc không đá hạng nhất) trong 3 mùa", "Tổng bottom3 mùa s−2 … s", TM),
    # ---- Người hâm mộ ----
    "avg_attendance": ("Người hâm mộ", "Khán giả trung bình sân nhà", "Trung bình các trận sân nhà có số liệu (cần ≥ 50% số trận). Mùa 2020/21 và 2021/22 để trống (COVID: không khán giả, rồi mỗi nước hạn chế một mức)", TM),
    "peak_attendance": ("Người hâm mộ", "Khán giả trận đông nhất mùa", "Dùng làm 'sức chứa thực tế' của mùa đó", TM),
    "att_prev3_mean": ("Người hâm mộ", "Khán giả trung bình 3 mùa TRƯỚC", "Trung bình avg_attendance mùa s−3 … s−1", TM),
    "log_attendance": ("Người hâm mộ", "Quy mô khán giả (thang log)", "log(1 + avg_attendance)", TM),
    "stadium_fill": ("Người hâm mộ", "Mức lấp đầy sân", "avg_attendance / peak_attendance (không dùng sức chứa hiện tại vì sai cho CLB từng đổi sân)", TM),
    "attendance_growth": ("Người hâm mộ", "Tăng trưởng khán giả", "log(avg_attendance / att_prev3_mean)", TM),
    # ---- Đội hình ----
    "squad_value": ("Đội hình", "Tổng giá trị đội hình (€)", "Cộng định giá gần nhất (trong 12 tháng trước ngày chốt) của 25 cầu thủ giá trị nhất thuộc CLB tại ngày chốt (cầu thủ chuyển đi sau lần định giá cuối thì tính cho CLB mới)", TM),
    "log_squad_value": ("Đội hình", "Giá trị đội hình (thang log)", "log(1 + squad_value)", TM),
    "n_valued_players": ("Đội hình", "Số cầu thủ có định giá", "Tối đa 25 (danh sách đăng ký UEFA)", TM),
    "avg_age": ("Đội hình", "Tuổi trung bình 25 cầu thủ giá trị nhất", "Tính tại ngày chốt", TM),
    "u23_value_share": ("Đội hình", "% giá trị đội hình nằm ở cầu thủ ≤ 23 tuổi", "Giá trị cầu thủ ≤ 23 / squad_value", TM),
    "squad_value_prev2": ("Đội hình", "Giá trị đội hình 2 mùa trước (€)", "squad_value mùa s−2 (kể cả khi CLB đá giải khác)", TM),
    "squad_value_growth_2y": ("Đội hình", "Tăng trưởng giá trị đội hình 2 mùa qua", "log(squad_value / squad_value_prev2)", TM),
    "star_dependence": ("Rủi ro", "Phụ thuộc ngôi sao", "Giá trị 3 cầu thủ đắt nhất / squad_value", TM),
    # ---- Tài chính (ước tính) ----
    "sales": ("Tài chính", "Tiền bán cầu thủ trong mùa (€)", "Tổng phí chuyển nhượng đi (phí không công bố = 0; bỏ giao dịch sau ngày chốt)", TM),
    "buys": ("Tài chính", "Tiền mua cầu thủ trong mùa (€)", "Tổng phí chuyển nhượng đến", TM),
    "sales_3y": ("Tài chính", "Tiền bán cầu thủ 3 mùa (€)", "Tổng sales mùa s−2 … s", TM),
    "buys_3y": ("Tài chính", "Tiền mua cầu thủ 3 mùa (€)", "Tổng buys mùa s−2 … s", TM),
    "net_transfer_3y_ratio": ("Tài chính", "Lãi/lỗ chuyển nhượng so với quy mô đội hình", "(sales_3y − buys_3y) / squad_value", TM),
    "sales_3y_ratio": ("Tài chính", "Khả năng 'bán cầu thủ ra tiền'", "sales_3y / squad_value", TM),
    # ---- Giải đấu, điều hành ----
    "league_log_avg_value": ("Giải đấu", "Độ giàu của giải", "Trung bình log_squad_value của các đội cùng giải, cùng mùa", TM),
    "manager_changes_3y": ("Điều hành", "Số lần thay HLV trong 3 mùa", "Số lần đổi sang HLV mới dẫn ≥ 3 trận liên tiếp (trợ lý ngồi thay 1–2 trận không tính), mùa s−2 … s", TM),
    "efficiency": ("Điều hành", "Thành tích vượt mức 'đáng lẽ' theo tiền", "Phần dư hồi quy ppg ~ log_squad_value trong từng giải-mùa (dương = làm tốt hơn số tiền bỏ ra)", TM),
    # ---- Chỉ số Giai đoạn 2 ----
    "elo": ("Thành tích", "Hệ số Elo tại ngày chốt (sức mạnh có tính đối thủ)", "Cập nhật sau từng trận giải VĐQG và cúp châu Âu (K = 20, sân nhà +65), xem model/elo.py", TM),
    "elo_change_1y": ("Thành tích", "Elo thay đổi so với 1 năm trước", "elo mùa s − elo mùa s−1", TM),
    "do_phu": ("Đội hình", "Độ phủ dữ liệu ra sân", "Số phút ghi nhận / (số trận × 90 × 11). Dưới 0,8 thì 3 chỉ số ra sân để trống", TM),
    "top_scorer_goal_share": ("Rủi ro", "% bàn thắng do 1 cầu thủ ghi", "Bàn của người ghi nhiều nhất / tổng bàn (đã loại khi sàng lọc)", TM),
    "u23_minutes_share": ("Đội hình", "% số phút do cầu thủ ≤ 23 tuổi đá", "Giải VĐQG, tuổi tại ngày thi đấu", TM),
    "minutes_continuity": ("Điều hành", "% số phút do cầu thủ đã đá cho CLB mùa trước", "Độ ổn định đội hình. CLB vừa lên hạng để trống", TM),
    "league_balance": ("Giải đấu", "Độ chênh lệch trong giải (thấp = cân bằng)", "Độ lệch chuẩn ppg các đội cùng giải-mùa (đã loại khi sàng lọc)", TM),
    "league_champions_5y": ("Giải đấu", "Số nhà vô địch khác nhau trong 5 mùa", "Mùa s−4 … s (đã loại khi sàng lọc)", TM),
    "fx_volatility_3y": ("Rủi ro", "Độ biến động tỷ giá 3 năm", "Độ lệch chuẩn thay đổi hằng ngày × √252; giải dùng € = 0", "ECB"),
    "fx_change_3y": ("Rủi ro", "Đồng tiền của giải tăng/mất giá so với € trong 3 năm", "Thang log, âm = mất giá; giải dùng € = 0", "ECB"),
    "views_en": ("Thương hiệu", "Lượt xem Wikipedia tiếng Anh cả mùa", "Tháng 7 năm s … tháng 6 năm s+1, cộng cả tên cũ của trang. Có từ mùa 2015/16", "Wikimedia"),
    "views_vi": ("Thương hiệu", "Lượt xem Wikipedia tiếng Việt cả mùa", "Như trên; chưa có trang tiếng Việt = 0", "Wikimedia"),
    "wiki_log_views_en": ("Thương hiệu", "Độ nổi tiếng toàn cầu (thang log)", "log(1 + views_en)", "Wikimedia"),
    "wiki_log_views_vi": ("Thương hiệu", "Sức hút ở Việt Nam (thang log)", "log(1 + views_vi)", "Wikimedia"),
    "wiki_views_growth": ("Thương hiệu", "Đà tăng lượt xem tiếng Anh sau 2 mùa", "log(views_en mùa s / mùa s−2) (chưa đủ mùa để kết luận, không dùng)", "Wikimedia"),
    # ---- Kết quả để kiểm chứng ----
    "future_growth": ("KẾT QUẢ (không dùng để chấm)", "Giá trị đội hình thay đổi sau 2 mùa", "log(squad_value mùa s+2 / squad_value mùa s). Chỉ dùng để kiểm chứng, KHÔNG đưa vào điểm", TM),
    # ---- Tầng 2: tài chính thật ----
    "revenue_eur_m": ("Tài chính thật (Tầng 2)", "Doanh thu (triệu €)", "Doanh thu mùa s−1 (vì Deloitte công bố trễ ~18 tháng)", "Deloitte Money League (qua Wikipedia)"),
    "rev_Br_eur_m": ("Tài chính thật (Tầng 2)", "Doanh thu bản quyền truyền hình (triệu €)", "", "Deloitte"),
    "rev_Ma_eur_m": ("Tài chính thật (Tầng 2)", "Doanh thu ngày thi đấu (triệu €)", "", "Deloitte"),
    "rev_Cm_eur_m": ("Tài chính thật (Tầng 2)", "Doanh thu thương mại (triệu €)", "", "Deloitte"),
    "log_revenue": ("Tài chính thật (Tầng 2)", "Quy mô doanh thu (log)", "log(revenue_eur_m)", "Deloitte"),
    "revenue_growth_3y": ("Tài chính thật (Tầng 2)", "Tăng trưởng doanh thu 3 năm", "log(doanh thu / doanh thu 3 năm trước)", "Deloitte"),
    "forbes_value_usd_m": ("Định giá (Tầng 2)", "Giá trị CLB theo Forbes (triệu USD)", "Danh sách năm Y gán cho mùa Y−1", "Forbes (qua Wikipedia)"),
    "forbes_value_eur_m": ("Định giá (Tầng 2)", "Giá trị CLB theo Forbes (triệu €)", "Đổi theo tỷ giá ECB ngày 30/6", "Forbes, ECB"),
    "ev_revenue": ("Định giá (Tầng 2)", "Giá CLB gấp bao nhiêu lần doanh thu", "forbes_value / forbes_revenue (thấp = rẻ)", "Forbes"),
    "asset_cover": ("Định giá (Tầng 2)", "Giá trị cầu thủ 'đỡ' được bao nhiêu % giá CLB", "squad_value / forbes_value_eur (cao = giá có tài sản bảo chứng)", "Transfermarkt, Forbes"),
    "debt_pct_value": ("Định giá (Tầng 2)", "Nợ / giá trị CLB (%)", "Chỉ có ở vài năm Forbes", "Forbes"),
    "operating_margin": ("Định giá (Tầng 2)", "Biên lợi nhuận hoạt động", "operating_income / revenue", "Forbes"),
}


def thong_ke(s: pd.Series) -> str:
    if not pd.api.types.is_numeric_dtype(s) or s.dropna().empty:
        return ""
    q = s.dropna()
    f = (lambda x: f"{x:,.0f}") if q.abs().median() >= 100 else (lambda x: f"{x:.2f}")
    return f"{f(q.min())} / {f(q.median())} / {f(q.max())}"


def bang(df: pd.DataFrame, cols, huong: dict, tru_cot: dict) -> str:
    rows = ["| Cột | Nhóm | Ý nghĩa | Cách tính | Nguồn | Trụ cột | Hướng | Trống (mọi mùa / mùa "
            f"{SCORE_SEASON}) | Nhỏ nhất / trung vị / lớn nhất |", "|---|---|---|---|---|---|---|---|---|"]
    now = df[df.season == SCORE_SEASON] if "season" in df else df
    for c in cols:
        nhom, y, ct, nguon = MO_TA[c]
        h = {1: "↑ cao tốt", -1: "↓ thấp tốt"}.get(huong.get(c), "")
        trong = f"{df[c].isna().mean():.0%} / {now[c].isna().mean():.0%}"
        rows.append(f"| `{c}` | {nhom} | {y} | {ct} | {nguon} | {tru_cot.get(c, '')} | {h} | {trong} | {"" if nhom == "Khoá" else thong_ke(df[c])} |")
    return "\n".join(rows)


def main():
    panel = pd.read_csv(ROOT / "data" / "processed" / "club_season_panel.csv")
    allp = {**PILLARS, **PILLARS_T2}
    huong = {i: d for p in allp.values() for i, d in p["chi_so"].items()}
    tru_cot = {i: k.split("_")[0] for k, p in allp.items() for i in p["chi_so"]}
    tru_cot |= {i: "Rủi ro" for i in RISK_LAYER} | {i: "Định giá" for i in VALUATION_LAYER}

    thieu = [c for c in panel.columns if c not in MO_TA] + [c for c in huong if c not in MO_TA]
    if thieu:
        print(f"!! Chưa có mô tả cho: {sorted(set(thieu))}. Hãy thêm vào MO_TA rồi chạy lại.")

    # Bảng Tầng 2: ghép tài chính vào panel như mô hình làm
    from finance import build_finance
    from tier2 import add_finance_features
    fin, _ = build_finance(panel[["club_id", "club_name"]].drop_duplicates())
    t2 = add_finance_features(panel, fin)
    t2 = t2[t2.revenue_eur_m.notna()]
    cot_t2 = [c for c in MO_TA if c in t2.columns and c not in panel.columns]

    chi_so = [i for p in PILLARS.values() for i in p["chi_so"]]
    tong = "\n".join(f"| {k.split('_')[0]} | {p['ten']} | " + ", ".join(f"`{i}` {'↑' if d > 0 else '↓'}"
                                                              for i, d in p["chi_so"].items()) + " |"
                     for k, p in allp.items())
    md = f"""# TỪ ĐIỂN BIẾN – MÔ HÌNH FIPS
*Tạo tự động bằng `python scripts/tao_tu_dien_bien.py`. Đừng sửa tay file này: sửa phần mô tả trong script rồi chạy lại.*

**Cách đọc:**
- **Hướng:** ↑ = càng cao càng tốt cho nhà đầu tư, ↓ = càng thấp càng tốt. Chỉ có ở cột được dùng để chấm điểm.
- **Trống:** tỷ lệ ô không có dữ liệu, trên mọi mùa và riêng mùa đang chấm ({SCORE_SEASON}/{(SCORE_SEASON + 1) % 100:02d}).
- **Chấm điểm:** mỗi chỉ số được đổi sang thang 0–100 theo thứ hạng phần trăm trong cùng mùa (chỉ số bị trống thì bỏ qua, trụ cột lấy trung bình các chỉ số còn lại).
  Điểm trụ cột = trung bình các chỉ số. Điểm FIPS = trung bình các trụ cột (trọng số bằng nhau).
- **Rủi ro / Định giá** ở cột Trụ cột: chỉ số dùng ở lớp Rủi ro hoặc lớp Định giá, không cộng vào điểm FIPS.

## 1. Tóm tắt: trụ cột → chỉ số

| Trụ cột | Tên | Chỉ số dùng để chấm |
|---|---|---|
{tong}

## 2. Bảng CLB × mùa (`data/processed/club_season_panel.csv`)
{len(panel):,} dòng, {panel.club_id.nunique()} CLB, mùa {panel.season.min()}/{(panel.season.min() + 1) % 100:02d}–{panel.season.max()}/{(panel.season.max() + 1) % 100:02d}, {len(panel.columns)} cột.
Mỗi dòng = 1 CLB trong 1 mùa ở 1 trong 12 giải VĐQG. Tổng {len(chi_so)} chỉ số dùng để chấm điểm Tầng 1.

{bang(panel, [c for c in panel.columns if c in MO_TA], huong, tru_cot)}

## 3. Cột tài chính Tầng 2 (chỉ CLB có trong Deloitte Money League)
{len(t2):,} dòng CLB × mùa, {t2.club_id.nunique()} CLB.

{bang(t2, cot_t2, huong, tru_cot)}
"""
    out = ROOT / "data" / "TU_DIEN_BIEN.md"
    out.write_text(md, encoding="utf-8")
    print(f"-> {out.relative_to(ROOT)}: {len(panel.columns)} cột panel + {len(cot_t2)} cột Tầng 2")


if __name__ == "__main__":
    main()
