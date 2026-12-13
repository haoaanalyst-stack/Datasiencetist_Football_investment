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
PILLARS = {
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

# Trọng số mặc định: bằng nhau. Có thể đổi cho khẩu vị riêng (tổng không cần = 1).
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
