# Graph Report - Datasiencetist_Football_investment  (2026-12-19)

## Corpus Check
- Corpus is ~29,871 words - fits in a single context window. You may not need a graph.

## Summary
- 405 nodes · 1166 edges · 10 communities
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 75 edges (avg confidence: 0.86)
- Token cost: 249,622 input · 0 output

## Community Hubs (Navigation)
- Tổng quan FIPS và nguồn dữ liệu
- Chấm điểm và trọng số
- Đối chiếu doanh thu Deloitte
- Kế hoạch và phễu 5 lớp
- Dựng bảng CLB x mùa
- Dự báo và gợi ý đầu tư
- Tải Wikipedia và thương hiệu
- Dữ liệu tài chính (Forbes, Deloitte)
- Sàng lọc chỉ số và lớp Rủi ro
- Hệ số Elo

## God Nodes (most connected - your core abstractions)
1. `README.md – FIPS: mô hình chấm điểm tiềm năng đầu tư CLB` - 49 edges
2. `KE_HOACH_THUC_HIEN.md – Kế hoạch xây dựng mô hình FIPS` - 33 edges
3. `THAY_DOI_17_12_2026.md – Thay đổi ngày 17/12/2026` - 31 edges
4. `build_panel_full()` - 23 edges
5. `KIEM_TRA_DU_LIEU.md – Kiểm tra độ đầy đủ của dữ liệu` - 22 edges
6. `TU_DIEN_BIEN.md – Từ điển biến` - 22 edges
7. `future_value_growth()` - 20 edges
8. `Mô hình FIPS (điểm 0–100 cho CLB)` - 18 edges
9. `score()` - 15 edges
10. `nguon_goc/README.md – Nguồn dữ liệu bổ sung` - 15 edges

## Surprising Connections (you probably didn't know these)
- `sensitivity()` --implements--> `Bước 3.4: Độ nhạy trọng số ±20%`  [INFERRED]
  model/do_vung.py → KE_HOACH_THUC_HIEN.md
- `build_panel_full()` --implements--> `Bảng CLB × mùa (club_season_panel.csv, 2.915 dòng)`  [INFERRED]
  model/features.py → data/TU_DIEN_BIEN.md
- `name_mapping()` --implements--> `Bước 1.3: Ghép tên CLB giữa các nguồn (58 tên, 0 sót)`  [INFERRED]
  model/finance.py → KE_HOACH_THUC_HIEN.md
- `walk_forward_fips()` --implements--> `Kiểm chứng "đi tới" theo thời gian (walk-forward)`  [INFERRED]
  model/scoring.py → KE_HOACH_THUC_HIEN.md
- `entropy_weights()` --implements--> `Trọng số Entropy`  [INFERRED]
  model/trong_so.py → KE_HOACH_THUC_HIEN.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Phễu quyết định 5 lớp** — ke_hoach_thuc_hien_lop_1_loc, ke_hoach_thuc_hien_lop_2_chat_luong, ke_hoach_thuc_hien_lop_3_tiem_nang, ke_hoach_thuc_hien_lop_4_dinh_gia, ke_hoach_thuc_hien_lop_5_rui_ro [EXTRACTED 1.00]
- **Bộ trụ cột chấm điểm Tầng 1** — data_tu_dien_bien_p1_thanh_tich, data_tu_dien_bien_p2_tai_san_doi_hinh, data_tu_dien_bien_p3_suc_manh_giai_dau, data_tu_dien_bien_p4_nguoi_ham_mo, data_tu_dien_bien_p5_tai_chinh_uoc_tinh, data_tu_dien_bien_p6_hieu_qua_dieu_hanh, ke_hoach_thuc_hien_p7_thuong_hieu [EXTRACTED 1.00]
- **Chuỗi chứng minh mô hình không "đẹp giả"** — readme_chong_nhin_truoc_tuong_lai, ke_hoach_thuc_hien_kiem_tra_ro_ri_thoi_gian, ke_hoach_thuc_hien_kiem_chung_di_toi, readme_kiem_chung_nguoc, ke_hoach_thuc_hien_do_nhay_trong_so [INFERRED 0.85]
- **Ba nguồn doanh thu của CLB** — outputs_doi_chieu_deloitte_1_schalke_2012_13_doanh_thu_ngay_thi_dau, outputs_doi_chieu_deloitte_1_schalke_2012_13_doanh_thu_ban_quyen_truyen_hinh, outputs_doi_chieu_deloitte_1_schalke_2012_13_doanh_thu_thuong_mai, outputs_doi_chieu_deloitte_1_schalke_2012_13_co_cau_doanh_thu_theo_nguon [EXTRACTED 1.00]
- **Cách chia tiền trung tâm của Premier League** — data_raw_nguon_goc_premier_league_pl_central_payments_2024_25_khoan_chia_deu, data_raw_nguon_goc_premier_league_pl_central_payments_2024_25_phi_tran_truyen_hinh_truc_tiep, data_raw_nguon_goc_premier_league_pl_central_payments_2024_25_khoan_theo_thu_hang, data_raw_nguon_goc_premier_league_pl_central_payments_2024_25_thuong_mai_trung_tam, data_raw_nguon_goc_premier_league_pl_central_payments_2024_25_tien_phan_phoi_trung_tam_premier_league [EXTRACTED 1.00]
- **Bộ ảnh đối chiếu số liệu trích từ PDF Deloitte** — outputs_doi_chieu_deloitte_1_schalke_2012_13, outputs_doi_chieu_deloitte_2_barcelona_2014_15, outputs_doi_chieu_deloitte_3_juventus_2014_15, outputs_doi_chieu_deloitte_4_schalke_2017_18, outputs_doi_chieu_deloitte_5_zenit_2017_18, outputs_doi_chieu_deloitte_6_borussia_2018_19, outputs_doi_chieu_deloitte_7_bayern_2019_20, outputs_doi_chieu_deloitte_8_juventus_2019_20, outputs_doi_chieu_deloitte_9_everton_2019_20, scripts_trich_deloitte_pdf [INFERRED 0.85]

## Communities (10 total, 0 thin omitted)

### Community 0 - "Tổng quan FIPS và nguồn dữ liệu"
Cohesion: 0.09
Nodes (58): nguon_goc/README.md – Nguồn dữ liệu bổ sung, Brand Finance Football 50 (2026, bản xem trước), ClubElo (máy chủ không phản hồi), Deloitte Football Money League, Doanh thu theo nguồn (vé, bản quyền, thương mại), Forbes định giá CLB (qua Wikipedia), Tiền bản quyền Premier League 2024/25, Tỷ giá ECB (EUR với GBP, TRY, DKK, USD) (+50 more)

### Community 1 - "Chấm điểm và trọng số"
Cohesion: 0.10
Nodes (23): Bước 3.3: Ablation – bỏ lần lượt từng trụ cột, ablation(), main(), sensitivity(), run(), future_value_growth(), main(), save() (+15 more)

### Community 2 - "Đối chiếu doanh thu Deloitte"
Cohesion: 0.10
Nodes (44): Bảng tiền Premier League trả cho 20 CLB mùa 2024/25 (tổng 2.833,6 triệu bảng), Khoản chia đều (Equal Share, trong nước và quốc tế), Khoản theo thứ hạng (Merit, trong nước và quốc tế), Phí theo số trận truyền hình trực tiếp (Facility Fees), Thương mại trung tâm của giải (Commercial), Tiền phân phối trung tâm của Premier League, Biểu đồ doanh thu theo nguồn 20 CLB 2012/13, đối chiếu Schalke 04 (198,2 triệu euro), Cơ cấu doanh thu theo nguồn (+36 more)

### Community 3 - "Kế hoạch và phễu 5 lớp"
Cohesion: 0.08
Nodes (45): Giá CLB / doanh thu (ev_revenue), Nguy cơ xuống hạng quá khứ (relegation_scares_3y), KE_HOACH_THUC_HIEN.md – Kế hoạch xây dựng mô hình FIPS, Bước 8.1: Backtest cả phễu (2015, 2017, 2019, 2021), Bước 5.4: Độ biến động, beta cổ phiếu 14 CLB niêm yết, Bước 8.4: Khoảng tin cậy thứ hạng bằng bootstrap, Bước 8.2: So với chiến lược ngây thơ, Bước 9.3: Dashboard Streamlit (+37 more)

### Community 4 - "Dựng bảng CLB x mùa"
Cohesion: 0.08
Nodes (21): build_panel(), build_panel_full(), _cutoff(), euro_games(), league_tables(), load_raw(), manager_changes(), _rolling_by_club() (+13 more)

### Community 5 - "Dự báo và gợi ý đầu tư"
Cohesion: 0.08
Nodes (18): ask_years(), main(), show(), pct(), strongest(), tier(), evaluate(), _fit() (+10 more)

### Community 6 - "Tải Wikipedia và thương hiệu"
Cohesion: 0.11
Nodes (18): wikipedia_luot_xem/README.md – Lượt xem Wikipedia của CLB, Hạn chế: không đếm lượt xem dưới tên trang cũ, Wikidata (ghép trang CLB bằng mã Transfermarkt P7223), Wikimedia Pageviews API, brand_features(), season_views(), get(), main() (+10 more)

### Community 7 - "Dữ liệu tài chính (Forbes, Deloitte)"
Cohesion: 0.13
Nodes (14): build_finance(), _clean(), load_deloitte(), load_forbes(), name_mapping(), _norm(), _num(), _season_from_file() (+6 more)

### Community 8 - "Sàng lọc chỉ số và lớp Rủi ro"
Cohesion: 0.19
Nodes (19): Lãi/lỗ chuyển nhượng ròng (net_transfer_3y_ratio), Điểm trung bình mỗi trận (ppg), Độ biến động phong độ (ppg_volatility), Phụ thuộc ngôi sao (star_dependence), % phút thi đấu của cầu thủ U23 (u23_minutes_share), Bước 2.3: Chỉ số từ dữ liệu ra sân (appearances), Giai đoạn 2: Bộ chỉ số đủ 8 khía cạnh, Hệ số Elo của CLB (bước 2.2, 69.106 trận) (+11 more)

### Community 9 - "Hệ số Elo"
Cohesion: 0.24
Nodes (6): build_elo(), _g(), initial_ratings(), load_games(), run_elo(), season_elo()

## Knowledge Gaps
- **9 isolated node(s):** `Bước 9.3: Dashboard Streamlit`, `Mức lấp đầy sân (stadium_fill)`, `pandas`, `Quốc tịch chủ sở hữu CLB`, `Zenit Saint Petersburg` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 90 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `KE_HOACH_THUC_HIEN.md – Kế hoạch xây dựng mô hình FIPS` connect `Kế hoạch và phễu 5 lớp` to `Tổng quan FIPS và nguồn dữ liệu`, `Chấm điểm và trọng số`, `Đối chiếu doanh thu Deloitte`, `Dựng bảng CLB x mùa`, `Dự báo và gợi ý đầu tư`, `Tải Wikipedia và thương hiệu`, `Sàng lọc chỉ số và lớp Rủi ro`, `Hệ số Elo`?**
  _High betweenness centrality (0.168) - this node is a cross-community bridge._
- **What connects `Bước 9.3: Dashboard Streamlit`, `Mức lấp đầy sân (stadium_fill)`, `pandas` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Tổng quan FIPS và nguồn dữ liệu` be split into smaller, more focused modules?**
  _Cohesion score 0.09409701928696669 - nodes in this community are weakly interconnected._
- **Why does `README.md – FIPS: mô hình chấm điểm tiềm năng đầu tư CLB` connect `Tổng quan FIPS và nguồn dữ liệu` to `Chấm điểm và trọng số`, `Kế hoạch và phễu 5 lớp`, `Dựng bảng CLB x mùa`, `Dự báo và gợi ý đầu tư`, `Dữ liệu tài chính (Forbes, Deloitte)`, `Sàng lọc chỉ số và lớp Rủi ro`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Should `Chấm điểm và trọng số` be split into smaller, more focused modules?**
  _Cohesion score 0.09713487071977638 - nodes in this community are weakly interconnected._
- **Why does `THAY_DOI_17_12_2026.md – Thay đổi ngày 17/12/2026` connect `Sàng lọc chỉ số và lớp Rủi ro` to `Tổng quan FIPS và nguồn dữ liệu`, `Chấm điểm và trọng số`, `Kế hoạch và phễu 5 lớp`, `Dựng bảng CLB x mùa`, `Dự báo và gợi ý đầu tư`, `Tải Wikipedia và thương hiệu`, `Hệ số Elo`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `Đối chiếu doanh thu Deloitte` be split into smaller, more focused modules?**
  _Cohesion score 0.09879336349924585 - nodes in this community are weakly interconnected._