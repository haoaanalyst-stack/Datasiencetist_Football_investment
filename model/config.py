"""Cấu hình mô hình chấm điểm tiềm năng đầu tư CLB (FIPS).

Muốn đổi giải đấu, mùa chấm điểm hay trọng số các trụ cột thì sửa ở file này.
"""
import sys
from pathlib import Path

# Console Windows mặc định không in được tiếng Việt -> ép UTF-8
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "transfermarkt"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"

# ----- Phạm vi -----
# 12 giải châu Âu có dữ liệu liên tục 2012 -> 2025/26.
# Bỏ Nga (RU1) và Ukraine (UKR1): bị cấm vận / chiến tranh, không phù hợp để đầu tư.
LEAGUES = {
    "GB1": "Premier League (Anh)",
    "ES1": "La Liga (Tây Ban Nha)",
    "IT1": "Serie A (Ý)",
    "L1": "Bundesliga (Đức)",
    "FR1": "Ligue 1 (Pháp)",
    "NL1": "Eredivisie (Hà Lan)",
    "PO1": "Liga Portugal (Bồ Đào Nha)",
    "TR1": "Süper Lig (Thổ Nhĩ Kỳ)",
    "BE1": "Pro League (Bỉ)",
    "SC1": "Premiership (Scotland)",
    "GR1": "Super League (Hy Lạp)",
    "DK1": "Superliga (Đan Mạch)",
}
EUROPEAN_CUPS = ["CL", "EL", "UCOL"]   # vòng bảng/vòng chính cúp châu Âu (không tính vòng loại)

# Mùa ký hiệu bằng năm bắt đầu: 2025 = mùa 2025/26
FIRST_SEASON = 2012
SCORE_SEASON = 2025                  # mùa dùng để chấm điểm hiện tại
LOOKBACK = 3                         # số mùa nhìn lại khi tính xu hướng / trung bình
BACKTEST_HORIZON = 2                 # kiểm chứng: giá trị đội hình thay đổi thế nào sau 2 mùa

# ----- Trụ cột và chỉ số -----
# direction = +1: càng cao càng tốt; -1: càng thấp càng tốt
# Mỗi chỉ số được đổi sang thang 0-100 bằng thứ hạng phần trăm trong cùng mùa,
# điểm trụ cột = trung bình các chỉ số, điểm tổng = trung bình có trọng số các trụ cột.
# ----- Bộ chỉ số BẢN 2 (sau sàng lọc bước 2.5, chốt 17/12/2026) -----
# Giữ/bỏ quyết định CHỈ dựa trên giai đoạn học 2013-2018 (xem outputs/sang_loc_chi_so.csv).
# Bỏ: ppg (trùng 98% với league_rank_pct), net_transfer_3y_ratio và ppg_volatility (ngược hướng, yếu),
#     league_balance, top_scorer_goal_share, league_champions_5y (yếu / quá ít mùa).
# star_dependence: ngược hướng nhưng ổn định -> chuyển sang lớp Rủi ro (RISK_LAYER), không vào điểm Tiềm năng.
# Tỷ giá (fx_change_3y, fx_volatility_3y): bạn chốt 18/12/2026 chuyển sang lớp Rủi ro sau ablation 3.3
#     (là rủi ro chứ không phải tiềm năng; trọng số học được chỉ ~5%; bỏ đi dự báo tốt hơn nhẹ).
# Thương hiệu (lượt xem Wikipedia): bạn chốt 19/12/2026 chuyển sang lớp Định giá (VALUATION_LAYER), vì đã thử
#     làm trụ cột P7 nhưng không cải thiện dự báo (trùng ~0,7 với Người hâm mộ và Giải đấu).
PILLARS = {
    "P1_thanh_tich": {
        "ten": "Thành tích",
        "chi_so": {
            "elo": +1,                    # hệ số Elo tại ngày chốt (sức mạnh thật, tính cả đối thủ)
            "elo_change_1y": +1,          # Elo thay đổi so với 1 năm trước
            "league_rank_pct": +1,        # vị trí trong giải (1 = vô địch)
            "euro_games_3y": +1,          # số trận cúp châu Âu 3 mùa gần nhất
            "ppg_trend": +1,              # điểm/trận mùa này - trung bình 3 mùa trước
        },
    },
    "P2_doi_hinh": {
        "ten": "Tài sản đội hình",
        "chi_so": {
            "log_squad_value": +1,        # tổng giá trị đội hình (log)
            "squad_value_growth_2y": +1,  # tăng trưởng giá trị đội hình 2 mùa qua
            "u23_value_share": +1,        # % giá trị nằm ở cầu thủ <= 23 tuổi
            "u23_minutes_share": +1,      # % số phút do cầu thủ <= 23 tuổi đá
            "avg_age": -1,                # tuổi trung bình (trẻ hơn = còn tăng giá)
        },
    },
    "P3_giai_dau": {
        "ten": "Sức mạnh giải đấu",
        "chi_so": {
            "league_log_avg_value": +1,   # giá trị đội hình TB của giải (đại diện tiền bản quyền)
            "relegation_scares_3y": -1,   # số mùa nằm trong nhóm 3 đội cuối (3 mùa)
        },
    },
    "P4_nguoi_ham_mo": {
        "ten": "Người hâm mộ",
        "chi_so": {
            "log_attendance": +1,         # khán giả trung bình sân nhà (log)
            "stadium_fill": +1,           # khán giả TB / khán giả cao nhất mùa
            "attendance_growth": +1,      # tăng trưởng khán giả so với 3 mùa trước
        },
    },
    "P5_tai_chinh": {
        "ten": "Tài chính (ước tính qua chuyển nhượng)",
        "chi_so": {
            "sales_3y_ratio": +1,         # tiền bán cầu thủ 3 mùa / giá trị đội hình
        },
    },
    "P6_dieu_hanh": {
        "ten": "Hiệu quả điều hành",
        "chi_so": {
            "manager_changes_3y": -1,     # số lần thay HLV trong 3 mùa
            "efficiency": +1,             # thành tích vượt mức "đáng lẽ" theo giá trị đội hình
            "minutes_continuity": +1,     # % số phút do cầu thủ đã đá cho CLB mùa trước
        },
    },
}

# Chỉ số dùng ở lớp RỦI RO (Giai đoạn 5), không cộng vào điểm Tiềm năng
RISK_LAYER = {
    "star_dependence": "% giá trị nằm ở 3 cầu thủ đắt nhất (rủi ro tập trung: bán/chấn thương 1 người là mất nhiều)",
    "fx_change_3y": "đồng tiền của giải tăng/mất giá so với € trong 3 năm (âm = mất giá, vd. lira Thổ Nhĩ Kỳ)",
    "fx_volatility_3y": "độ biến động tỷ giá 3 năm (0 với các giải dùng €)",
}

# Chỉ số dùng ở lớp ĐỊNH GIÁ (Giai đoạn 6): giải thích CLB ĐÁNG GIÁ bao nhiêu, không cộng vào điểm Tiềm năng
VALUATION_LAYER = {
    "wiki_log_views_en": "lượt xem Wikipedia tiếng Anh cả mùa (log): độ nổi tiếng toàn cầu",
    "wiki_log_views_vi": "lượt xem Wikipedia tiếng Việt cả mùa (log): sức hút ở Việt Nam (0 nếu chưa có trang)",
}

# ----- Bộ chỉ số BẢN 1 (trước sàng lọc) - giữ lại để so sánh ở bước 3.1 -----
PILLARS_V1 = {
    "P1_thanh_tich": {
        "ten": "Thành tích",
        "chi_so": {
            "ppg": +1,                    # điểm/trận ở giải quốc nội
            "ppg_trend": +1,              # điểm/trận mùa này - trung bình 3 mùa trước
            "league_rank_pct": +1,        # vị trí trong giải (1 = vô địch)
            "euro_games_3y": +1,          # số trận cúp châu Âu 3 mùa gần nhất
        },
    },
    "P2_doi_hinh": {
        "ten": "Tài sản đội hình",
        "chi_so": {
            "log_squad_value": +1,        # tổng giá trị đội hình (log)
            "squad_value_growth_2y": +1,  # tăng trưởng giá trị đội hình 2 mùa qua
            "u23_value_share": +1,        # % giá trị nằm ở cầu thủ <= 23 tuổi
            "avg_age": -1,                # tuổi trung bình (trẻ hơn = còn tăng giá)
        },
    },
    "P3_giai_dau": {
        "ten": "Sức mạnh giải đấu",
        "chi_so": {
            "league_log_avg_value": +1,   # giá trị đội hình TB của giải (đại diện tiền bản quyền)
            "relegation_scares_3y": -1,   # số mùa nằm trong nhóm 3 đội cuối (3 mùa)
        },
    },
    "P4_nguoi_ham_mo": {
        "ten": "Người hâm mộ",
        "chi_so": {
            "log_attendance": +1,         # khán giả trung bình sân nhà (log)
            "stadium_fill": +1,           # % lấp đầy sân
            "attendance_growth": +1,      # tăng trưởng khán giả so với 3 mùa trước
        },
    },
    "P5_tai_chinh": {
        "ten": "Tài chính (ước tính qua chuyển nhượng)",
        "chi_so": {
            "net_transfer_3y_ratio": +1,  # (tiền bán - tiền mua) 3 mùa / giá trị đội hình
            "sales_3y_ratio": +1,         # tiền bán cầu thủ 3 mùa / giá trị đội hình
        },
    },
    "P6_dieu_hanh": {
        "ten": "Hiệu quả điều hành",
        "chi_so": {
            "manager_changes_3y": -1,     # số lần thay HLV trong 3 mùa
            "efficiency": +1,             # thành tích vượt mức "đáng lẽ" theo giá trị đội hình
        },
    },
    "P7_rui_ro": {
        "ten": "An toàn (rủi ro thấp)",
        "chi_so": {
            "star_dependence": -1,        # % giá trị nằm ở 3 cầu thủ đắt nhất
            "ppg_volatility": -1,         # độ biến động điểm/trận qua các mùa
        },
    },
}

# Trọng số: chốt BẰNG NHAU ngày 19/12/2026 (bước 3.2). Đã thử 4 cách; sau khi sửa dữ liệu ngày 18/12, "học từ
# dữ liệu" không còn tốt hơn (Spearman 2 năm: 0,285 so với 0,289) và cho cùng 10 CLB trong top 10
# -> chọn cách đơn giản (nguyên tắc Q5). Đổi thành "hoc_tu_du_lieu" nếu muốn dùng scoring.data_weights.
WEIGHT_METHOD = "bang_nhau"
WEIGHTS = {k: 1.0 for k in PILLARS}

# Các khía cạnh CHƯA có dữ liệu -> ghi rõ trong báo cáo, bổ sung sau.
MISSING_ASPECTS = {
    "Tài chính thật": "doanh thu theo nguồn, lương/doanh thu, lợi nhuận, nợ, EV/Doanh thu (cần nhập tay vào data/raw/manual/finance_manual.csv)",
    "Thương hiệu": "nhà tài trợ, giá trị thương hiệu, sentiment báo chí, scandal",
    "Người hâm mộ online": "lượt theo dõi mạng xã hội, tốc độ tăng, độ tuổi/quốc gia của fan",
    "Ban điều hành": "cơ cấu sở hữu, kinh nghiệm lãnh đạo, mức minh bạch",
    "Quy định": "án phạt luật cân bằng tài chính (FFP / squad cost ratio), luật sở hữu đa CLB",
    "Khả năng thoái vốn": "các thương vụ mua bán CLB gần đây và mức định giá",
}
