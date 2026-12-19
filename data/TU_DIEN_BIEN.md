# TỪ ĐIỂN BIẾN – MÔ HÌNH FIPS
*Tạo tự động bằng `python scripts/tao_tu_dien_bien.py`. Đừng sửa tay file này: sửa phần mô tả trong script rồi chạy lại.*

**Cách đọc:**
- **Hướng:** ↑ = càng cao càng tốt cho nhà đầu tư, ↓ = càng thấp càng tốt. Chỉ có ở cột được dùng để chấm điểm.
- **Trống:** tỷ lệ ô không có dữ liệu, trên mọi mùa và riêng mùa đang chấm (2025/26).
- **Chấm điểm:** mỗi chỉ số được đổi sang thang 0–100 theo thứ hạng phần trăm trong cùng mùa (chỉ số bị trống thì bỏ qua, trụ cột lấy trung bình các chỉ số còn lại).
  Điểm trụ cột = trung bình các chỉ số. Điểm FIPS = trung bình các trụ cột (trọng số bằng nhau).
- **Rủi ro / Định giá** ở cột Trụ cột: chỉ số dùng ở lớp Rủi ro hoặc lớp Định giá, không cộng vào điểm FIPS.

## 1. Tóm tắt: trụ cột → chỉ số

| Trụ cột | Tên | Chỉ số dùng để chấm |
|---|---|---|
| P1 | Thành tích | `elo` ↑, `elo_change_1y` ↑, `league_rank_pct` ↑, `euro_games_3y` ↑, `ppg_trend` ↑ |
| P2 | Tài sản đội hình | `log_squad_value` ↑, `squad_value_growth_2y` ↑, `u23_value_share` ↑, `u23_minutes_share` ↑, `avg_age` ↓ |
| P3 | Sức mạnh giải đấu | `league_log_avg_value` ↑, `relegation_scares_3y` ↓ |
| P4 | Người hâm mộ | `log_attendance` ↑, `stadium_fill` ↑, `attendance_growth` ↑ |
| P5 | Tài chính (ước tính qua chuyển nhượng) | `sales_3y_ratio` ↑ |
| P6 | Hiệu quả điều hành | `manager_changes_3y` ↓, `efficiency` ↑, `minutes_continuity` ↑ |
| P8 | Tài chính thật (Deloitte) | `log_revenue` ↑, `revenue_growth_3y` ↑ |
| P9 | Định giá hấp dẫn (Forbes) | `ev_revenue` ↓, `asset_cover` ↑ |

## 2. Bảng CLB × mùa (`data/processed/club_season_panel.csv`)
2,915 dòng, 378 CLB, mùa 2012/13–2025/26, 59 cột.
Mỗi dòng = 1 CLB trong 1 mùa ở 1 trong 12 giải VĐQG. Tổng 19 chỉ số dùng để chấm điểm Tầng 1.

| Cột | Nhóm | Ý nghĩa | Cách tính | Nguồn | Trụ cột | Hướng | Trống (mọi mùa / mùa 2025) | Nhỏ nhất / trung vị / lớn nhất |
|---|---|---|---|---|---|---|---|---|
| `club_id` | Khoá | Mã CLB | Mã số của Transfermarkt, dùng để ghép mọi bảng | Transfermarkt |  |  | 0% / 0% |  |
| `season` | Khoá | Mùa giải (năm bắt đầu) | 2025 = mùa 2025/26. Ngày chốt: 30/6 năm sau (riêng 2019/20: 31/8/2020) | Transfermarkt |  |  | 0% / 0% |  |
| `competition_id` | Khoá | Mã giải VĐQG | GB1 = Premier League, ES1 = La Liga... | Transfermarkt |  |  | 0% / 0% |  |
| `games` | Thành tích | Số trận ở giải VĐQG trong mùa | Đếm trận | Transfermarkt |  |  | 0% / 0% | 22.00 / 34.00 / 40.00 |
| `points` | Thành tích | Tổng điểm | Thắng 3, hoà 1, thua 0 | Transfermarkt |  |  | 0% / 0% | 7.00 / 44.00 / 106.00 |
| `gd` | Thành tích | Hiệu số bàn thắng | Bàn thắng − bàn thua | Transfermarkt |  |  | 0% / 0% | -77.00 / -4.00 / 90.00 |
| `gf` | Thành tích | Số bàn thắng |  | Transfermarkt |  |  | 0% / 0% | 7.00 / 44.00 / 122.00 |
| `ppg` | Thành tích | Điểm trung bình mỗi trận | points / games | Transfermarkt |  |  | 0% / 0% | 0.21 / 1.27 / 2.83 |
| `rank` | Thành tích | Thứ hạng cuối mùa (1 = vô địch) | Xếp theo điểm, hiệu số, bàn thắng (tự tính từ kết quả trận) | Transfermarkt |  |  | 0% / 0% | 1.00 / 9.00 / 21.00 |
| `n_clubs` | Thành tích | Số đội trong giải mùa đó |  | Transfermarkt |  |  | 0% / 0% | 12.00 / 18.00 / 21.00 |
| `league_rank_pct` | Thành tích | Vị trí quy đổi 0–1 (1 = vô địch, 0 = bét bảng) | 1 − (rank − 1) / (n_clubs − 1) | Transfermarkt | P1 | ↑ cao tốt | 0% / 0% | 0.00 / 0.50 / 1.00 |
| `bottom3` | Thành tích | Có nằm trong 3 đội cuối bảng không (1/0) | rank > n_clubs − 3 | Transfermarkt |  |  | 0% / 0% | 0.00 / 0.00 / 1.00 |
| `avg_attendance` | Người hâm mộ | Khán giả trung bình sân nhà | Trung bình các trận sân nhà có số liệu (cần ≥ 50% số trận). Mùa 2020/21 và 2021/22 để trống (COVID: không khán giả, rồi mỗi nước hạn chế một mức) | Transfermarkt |  |  | 15% / 0% | 523 / 16,194 / 83,498 |
| `peak_attendance` | Người hâm mộ | Khán giả trận đông nhất mùa | Dùng làm 'sức chứa thực tế' của mùa đó | Transfermarkt |  |  | 15% / 0% | 1,244 / 21,538 / 99,354 |
| `manager_changes_3y` | Điều hành | Số lần thay HLV trong 3 mùa | Số lần đổi sang HLV mới dẫn ≥ 3 trận liên tiếp (trợ lý ngồi thay 1–2 trận không tính), mùa s−2 … s | Transfermarkt | P6 | ↓ thấp tốt | 0% / 0% | 0.00 / 2.00 / 10.00 |
| `squad_value` | Đội hình | Tổng giá trị đội hình (€) | Cộng định giá gần nhất (trong 12 tháng trước ngày chốt) của 25 cầu thủ giá trị nhất thuộc CLB tại ngày chốt (cầu thủ chuyển đi sau lần định giá cuối thì tính cho CLB mới) | Transfermarkt |  |  | 0% / 0% | 2,800,000 / 53,300,000 / 1,396,000,000 |
| `n_valued_players` | Đội hình | Số cầu thủ có định giá | Tối đa 25 (danh sách đăng ký UEFA) | Transfermarkt |  |  | 0% / 0% | 4.00 / 25.00 / 25.00 |
| `avg_age` | Đội hình | Tuổi trung bình 25 cầu thủ giá trị nhất | Tính tại ngày chốt | Transfermarkt | P2 | ↓ thấp tốt | 0% / 0% | 22.33 / 26.68 / 31.07 |
| `u23_value_share` | Đội hình | % giá trị đội hình nằm ở cầu thủ ≤ 23 tuổi | Giá trị cầu thủ ≤ 23 / squad_value | Transfermarkt | P2 | ↑ cao tốt | 0% / 0% | 0.00 / 0.16 / 0.88 |
| `star_dependence` | Rủi ro | Phụ thuộc ngôi sao | Giá trị 3 cầu thủ đắt nhất / squad_value | Transfermarkt | Rủi ro |  | 0% / 0% | 0.16 / 0.35 / 0.93 |
| `euro_games` | Thành tích | Số trận cúp châu Âu trong mùa | Champions League, Europa League, Conference League | Transfermarkt |  |  | 0% / 0% | 0.00 / 0.00 / 17.00 |
| `sales` | Tài chính | Tiền bán cầu thủ trong mùa (€) | Tổng phí chuyển nhượng đi (phí không công bố = 0; bỏ giao dịch sau ngày chốt) | Transfermarkt |  |  | 0% / 0% | 0 / 3,000,000 / 330,350,000 |
| `buys` | Tài chính | Tiền mua cầu thủ trong mùa (€) | Tổng phí chuyển nhượng đến | Transfermarkt |  |  | 0% / 0% | 0 / 2,900,000 / 616,250,000 |
| `club_name` | Khoá | Tên CLB |  | Transfermarkt |  |  | 0% / 0% |  |
| `league_name` | Khoá | Tên giải VĐQG |  | config.py |  |  | 0% / 0% |  |
| `squad_value_prev2` | Đội hình | Giá trị đội hình 2 mùa trước (€) | squad_value mùa s−2 (kể cả khi CLB đá giải khác) | Transfermarkt |  |  | 0% / 1% | 125,000 / 46,300,000 / 1,373,000,000 |
| `log_squad_value` | Đội hình | Giá trị đội hình (thang log) | log(1 + squad_value) | Transfermarkt | P2 | ↑ cao tốt | 0% / 0% | 14.85 / 17.79 / 21.06 |
| `squad_value_growth_2y` | Đội hình | Tăng trưởng giá trị đội hình 2 mùa qua | log(squad_value / squad_value_prev2) | Transfermarkt | P2 | ↑ cao tốt | 0% / 1% | -1.44 / 0.07 / 4.58 |
| `euro_games_3y` | Thành tích | Số trận cúp châu Âu 3 mùa gần nhất | Tổng euro_games mùa s−2 … s | Transfermarkt | P1 | ↑ cao tốt | 0% / 0% | 0.00 / 0.00 / 45.00 |
| `ppg_prev3_mean` | Thành tích | Điểm/trận trung bình 3 mùa TRƯỚC | Trung bình ppg mùa s−3 … s−1 | Transfermarkt |  |  | 15% / 7% | 0.42 / 1.32 / 2.68 |
| `ppg_volatility` | Rủi ro | Độ biến động phong độ | Độ lệch chuẩn ppg 5 mùa gần nhất (cần ≥ 3 mùa) | Transfermarkt |  |  | 28% / 12% | 0.00 / 0.21 / 0.64 |
| `att_prev3_mean` | Người hâm mộ | Khán giả trung bình 3 mùa TRƯỚC | Trung bình avg_attendance mùa s−3 … s−1 | Transfermarkt |  |  | 17% / 7% | 523 / 17,034 / 83,498 |
| `sales_3y` | Tài chính | Tiền bán cầu thủ 3 mùa (€) | Tổng sales mùa s−2 … s | Transfermarkt |  |  | 0% / 0% | 0 / 9,500,000 / 801,250,000 |
| `buys_3y` | Tài chính | Tiền mua cầu thủ 3 mùa (€) | Tổng buys mùa s−2 … s | Transfermarkt |  |  | 0% / 0% | 0 / 7,150,000 / 1,356,350,000 |
| `relegation_scares_3y` | Giải đấu | Số mùa nằm nhóm 3 đội cuối (hoặc không đá hạng nhất) trong 3 mùa | Tổng bottom3 mùa s−2 … s | Transfermarkt | P3 | ↓ thấp tốt | 0% / 0% | 0.00 / 0.00 / 3.00 |
| `ppg_trend` | Thành tích | Phong độ đang lên hay xuống | ppg − ppg_prev3_mean | Transfermarkt | P1 | ↑ cao tốt | 15% / 7% | -1.16 / -0.03 / 1.06 |
| `log_attendance` | Người hâm mộ | Quy mô khán giả (thang log) | log(1 + avg_attendance) | Transfermarkt | P4 | ↑ cao tốt | 15% / 0% | 6.26 / 9.69 / 11.33 |
| `stadium_fill` | Người hâm mộ | Mức lấp đầy sân | avg_attendance / peak_attendance (không dùng sức chứa hiện tại vì sai cho CLB từng đổi sân) | Transfermarkt | P4 | ↑ cao tốt | 15% / 0% | 0.10 / 0.78 / 1.00 |
| `attendance_growth` | Người hâm mộ | Tăng trưởng khán giả | log(avg_attendance / att_prev3_mean) | Transfermarkt | P4 | ↑ cao tốt | 31% / 7% | -1.46 / 0.00 / 1.48 |
| `net_transfer_3y_ratio` | Tài chính | Lãi/lỗ chuyển nhượng so với quy mô đội hình | (sales_3y − buys_3y) / squad_value | Transfermarkt |  |  | 0% / 0% | -1.00 / 0.01 / 2.80 |
| `sales_3y_ratio` | Tài chính | Khả năng 'bán cầu thủ ra tiền' | sales_3y / squad_value | Transfermarkt | P5 | ↑ cao tốt | 0% / 0% | 0.00 / 0.19 / 4.21 |
| `league_log_avg_value` | Giải đấu | Độ giàu của giải | Trung bình log_squad_value của các đội cùng giải, cùng mùa | Transfermarkt | P3 | ↑ cao tốt | 0% / 0% | 16.46 / 17.65 / 20.15 |
| `efficiency` | Điều hành | Thành tích vượt mức 'đáng lẽ' theo tiền | Phần dư hồi quy ppg ~ log_squad_value trong từng giải-mùa (dương = làm tốt hơn số tiền bỏ ra) | Transfermarkt | P6 | ↑ cao tốt | 0% / 0% | -1.05 / -0.00 / 0.89 |
| `elo` | Thành tích | Hệ số Elo tại ngày chốt (sức mạnh có tính đối thủ) | Cập nhật sau từng trận giải VĐQG và cúp châu Âu (K = 20, sân nhà +65), xem model/elo.py | Transfermarkt | P1 | ↑ cao tốt | 0% / 0% | 1,440 / 1,915 / 2,412 |
| `elo_change_1y` | Thành tích | Elo thay đổi so với 1 năm trước | elo mùa s − elo mùa s−1 | Transfermarkt | P1 | ↑ cao tốt | 13% / 4% | -219.20 / -6.06 / 281.05 |
| `do_phu` | Đội hình | Độ phủ dữ liệu ra sân | Số phút ghi nhận / (số trận × 90 × 11). Dưới 0,8 thì 3 chỉ số ra sân để trống | Transfermarkt |  |  | 0% / 0% | 0.03 / 1.00 / 1.01 |
| `top_scorer_goal_share` | Rủi ro | % bàn thắng do 1 cầu thủ ghi | Bàn của người ghi nhiều nhất / tổng bàn (đã loại khi sàng lọc) | Transfermarkt |  |  | 1% / 0% | 0.11 / 0.24 / 0.62 |
| `u23_minutes_share` | Đội hình | % số phút do cầu thủ ≤ 23 tuổi đá | Giải VĐQG, tuổi tại ngày thi đấu | Transfermarkt | P2 | ↑ cao tốt | 1% / 0% | 0.00 / 0.18 / 0.90 |
| `minutes_continuity` | Điều hành | % số phút do cầu thủ đã đá cho CLB mùa trước | Độ ổn định đội hình. CLB vừa lên hạng để trống | Transfermarkt | P6 | ↑ cao tốt | 21% / 15% | 0.08 / 0.66 / 1.00 |
| `league_balance` | Giải đấu | Độ chênh lệch trong giải (thấp = cân bằng) | Độ lệch chuẩn ppg các đội cùng giải-mùa (đã loại khi sàng lọc) | Transfermarkt |  |  | 0% / 0% | 0.31 / 0.48 / 0.63 |
| `league_champions_5y` | Giải đấu | Số nhà vô địch khác nhau trong 5 mùa | Mùa s−4 … s (đã loại khi sàng lọc) | Transfermarkt |  |  | 29% / 0% | 1.00 / 3.00 / 4.00 |
| `fx_volatility_3y` | Rủi ro | Độ biến động tỷ giá 3 năm | Độ lệch chuẩn thay đổi hằng ngày × √252; giải dùng € = 0 | ECB | Rủi ro |  | 2% / 0% | 0.00 / 0.00 / 0.27 |
| `fx_change_3y` | Rủi ro | Đồng tiền của giải tăng/mất giá so với € trong 3 năm | Thang log, âm = mất giá; giải dùng € = 0 | ECB | Rủi ro |  | 2% / 0% | -1.31 / 0.00 / 0.12 |
| `views_en` | Thương hiệu | Lượt xem Wikipedia tiếng Anh cả mùa | Tháng 7 năm s … tháng 6 năm s+1, cộng cả tên cũ của trang. Có từ mùa 2015/16 | Wikimedia |  |  | 22% / 0% | 5,205 / 276,643 / 9,413,113 |
| `views_vi` | Thương hiệu | Lượt xem Wikipedia tiếng Việt cả mùa | Như trên; chưa có trang tiếng Việt = 0 | Wikimedia |  |  | 21% / 0% | 0 / 1,078 / 449,926 |
| `wiki_log_views_en` | Thương hiệu | Độ nổi tiếng toàn cầu (thang log) | log(1 + views_en) | Wikimedia | Định giá |  | 22% / 0% | 8.56 / 12.53 / 16.06 |
| `wiki_views_growth` | Thương hiệu | Đà tăng lượt xem tiếng Anh sau 2 mùa | log(views_en mùa s / mùa s−2) (chưa đủ mùa để kết luận, không dùng) | Wikimedia |  |  | 48% / 18% | -1.62 / 0.02 / 1.59 |
| `wiki_log_views_vi` | Thương hiệu | Sức hút ở Việt Nam (thang log) | log(1 + views_vi) | Wikimedia | Định giá |  | 21% / 0% | 0.00 / 6.98 / 13.02 |
| `future_growth` | KẾT QUẢ (không dùng để chấm) | Giá trị đội hình thay đổi sau 2 mùa | log(squad_value mùa s+2 / squad_value mùa s). Chỉ dùng để kiểm chứng, KHÔNG đưa vào điểm | Transfermarkt |  |  | 14% / 100% | -6.57 / -0.05 / 1.62 |

## 3. Cột tài chính Tầng 2 (chỉ CLB có trong Deloitte Money League)
412 dòng CLB × mùa, 53 CLB.

| Cột | Nhóm | Ý nghĩa | Cách tính | Nguồn | Trụ cột | Hướng | Trống (mọi mùa / mùa 2025) | Nhỏ nhất / trung vị / lớn nhất |
|---|---|---|---|---|---|---|---|---|
| `revenue_eur_m` | Tài chính thật (Tầng 2) | Doanh thu (triệu €) | Doanh thu mùa s−1 (vì Deloitte công bố trễ ~18 tháng) | Deloitte Money League (qua Wikipedia) |  |  | 0% / 0% | 96 / 256 / 1,161 |
| `rev_Br_eur_m` | Tài chính thật (Tầng 2) | Doanh thu bản quyền truyền hình (triệu €) |  | Deloitte |  |  | 90% / 35% | 95 / 217 / 343 |
| `rev_Ma_eur_m` | Tài chính thật (Tầng 2) | Doanh thu ngày thi đấu (triệu €) |  | Deloitte |  |  | 90% / 35% | 33.90 / 92.90 / 247.60 |
| `rev_Cm_eur_m` | Tài chính thật (Tầng 2) | Doanh thu thương mại (triệu €) |  | Deloitte |  |  | 90% / 35% | 43 / 227 / 594 |
| `log_revenue` | Tài chính thật (Tầng 2) | Quy mô doanh thu (log) | log(revenue_eur_m) | Deloitte | P8 | ↑ cao tốt | 0% / 0% | 4.57 / 5.54 / 7.06 |
| `revenue_growth_3y` | Tài chính thật (Tầng 2) | Tăng trưởng doanh thu 3 năm | log(doanh thu / doanh thu 3 năm trước) | Deloitte | P8 | ↑ cao tốt | 21% / 23% | -0.46 / 0.20 / 1.03 |
| `forbes_value_usd_m` | Định giá (Tầng 2) | Giá trị CLB theo Forbes (triệu USD) | Danh sách năm Y gán cho mùa Y−1 | Forbes (qua Wikipedia) |  |  | 38% / 29% | 263 / 1,400 / 9,500 |
| `forbes_value_eur_m` | Định giá (Tầng 2) | Giá trị CLB theo Forbes (triệu €) | Đổi theo tỷ giá ECB ngày 30/6 | Forbes, ECB |  |  | 38% / 29% | 201 / 1,233 / 8,338 |
| `ev_revenue` | Định giá (Tầng 2) | Giá CLB gấp bao nhiêu lần doanh thu | forbes_value / forbes_revenue (thấp = rẻ) | Forbes | P9 | ↓ thấp tốt | 38% / 29% | 0.80 / 3.47 / 8.34 |
| `asset_cover` | Định giá (Tầng 2) | Giá trị cầu thủ 'đỡ' được bao nhiêu % giá CLB | squad_value / forbes_value_eur (cao = giá có tài sản bảo chứng) | Transfermarkt, Forbes | P9 | ↑ cao tốt | 38% / 29% | 0.12 / 0.32 / 1.36 |
| `debt_pct_value` | Định giá (Tầng 2) | Nợ / giá trị CLB (%) | Chỉ có ở vài năm Forbes | Forbes |  |  | 58% / 100% | 0.00 / 5.00 / 101.00 |
| `operating_margin` | Định giá (Tầng 2) | Biên lợi nhuận hoạt động | operating_income / revenue | Forbes |  |  | 83% / 100% | -0.56 / 0.09 / 0.29 |
