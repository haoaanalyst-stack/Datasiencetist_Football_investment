# Nguồn dữ liệu bổ sung (tải ngày 13/12/2026)

Thư mục này giữ **nguyên bản file gốc** tải từ nguồn chính thức, không sửa gì.
Bảng đã trích ra từ các file này nằm ở `data/raw/trich_xuat/`. Mỗi bảng có cột `source_file`
để bạn mở đúng file gốc ra đối chiếu.

**Danh sách đầy đủ:** [`DANH_MUC_NGUON.csv`](DANH_MUC_NGUON.csv). File này ghi cho từng file:
link gốc, ngày tải, dung lượng, mã kiểm tra `sha256` và tình trạng file có nguyên vẹn không.

## Có gì trong đây

| Thư mục | Nội dung | Dùng cho trụ cột |
|---|---|---|
| `deloitte_money_league/` | Báo cáo Deloitte Football Money League bản PDF 2014→2022 (mùa 2012/13→2020/21), bản trang web 2024→2026 | Tài chính: doanh thu theo nguồn |
| `uefa_ecfil/` | Báo cáo tài chính CLB châu Âu của UEFA: bản 02/2024 và bản 02/2026 | Tài chính, Sở hữu, Quy định |
| `brand_finance/` | Brand Finance Football 50 năm 2026 (**bản xem trước**) | Thương hiệu |
| `premier_league/` | Báo cáo thường niên Premier League 2024/25, ảnh bảng tiền chia cho 20 CLB mùa 2024/25 | Giải đấu: tiền bản quyền |
| `ecb_ty_gia/` | Tỷ giá hằng ngày EUR với GBP, TRY, DKK, USD từ 2012, do Ngân hàng Trung ương châu Âu công bố | Rủi ro tỷ giá, quy đổi tiền |
| `wikipedia/` | 5 trang: Deloitte Money League, Forbes định giá CLB, chủ sở hữu CLB Anh, sở hữu nhiều CLB, hệ số UEFA | Tài chính, Định giá, Ban điều hành |

Ngoài ra, thư mục `data/raw/transfermarkt/` có thêm **`appearances.csv`** (bàn thắng và phút thi
đấu của từng cầu thủ ở từng trận) và **`national_teams.csv`**, lấy từ bộ Kaggle cùng phiên bản 679.

## Bảng đã trích sẵn (`data/raw/trich_xuat/`)

| File | Nội dung |
|---|---|
| `wiki_deloitte_money_league_*.csv` | 20 bảng doanh thu top 20–30 CLB, mỗi bảng 1 mùa từ 2005/06 đến 2024/25, chia theo bản quyền (Br), ngày thi đấu (Ma), thương mại (Cm) |
| `wiki_forbes_gia_tri_clb_*.csv` | Giá trị CLB theo Forbes (USD), mỗi bảng 1 năm từ 2007 đến 2026 |
| `wiki_chu_so_huu_clb_anh_*.csv` | Chủ sở hữu các CLB Anh, theo từng hạng đấu |
| `wiki_so_huu_nhieu_clb_01_Examples.csv` | Ví dụ các tập đoàn sở hữu nhiều CLB |
| `wiki_he_so_uefa_*.csv` | Bảng xếp hạng hệ số UEFA hiện tại |
| `deloitte_doanh_thu_theo_nguon.csv` | Doanh thu theo nguồn (vé / bản quyền / thương mại) trích từ 8 PDF Deloitte, mùa 2012/13 → 2019/20. Cột `kiem_tra` = `khop` khi tổng 3 nguồn khớp tổng Wikipedia (sai lệch ≤1%); cột `trang_pdf` để mở đúng trang đối chiếu. Chạy lại: `python scripts/trich_deloitte_pdf.py` |
| `pl_central_payments_2024_25.csv` | Tiền Premier League chia cho 20 CLB mùa 2024/25, **chép tay từ ảnh gốc** (tổng các cột đã khớp với dòng tổng trong ảnh) |
| `ty_gia_eur_hang_ngay.csv` | 4 loại tỷ giá gộp thành 1 bảng |

Muốn trích lại thì chạy `python scripts/trich_xuat_nguon.py`.

## Đã thử nhưng chưa lấy được

| Nguồn | Lý do | Cách xử lý |
|---|---|---|
| ClubElo (điểm Elo) | Máy chủ `api.clubelo.com` không phản hồi (hết thời gian chờ) | Thử lại sau bằng `scripts/03_clubelo.py` ở folder dự án cũ |
| Deloitte Money League 2023 | Deloitte không còn trang của bản này | Dùng bảng Wikipedia, mùa 2021/22 |
| Google Trends | Không có API chính thức, thường bị chặn khi tải tự động | Tải tay trên trends.google.com, tối đa 5 CLB mỗi lần |
| Tiền bản quyền PL các mùa trước | Mỗi mùa là một ảnh riêng trên từng bài viết | Mở các bài "central payments" cũ trên premierleague.com |

## Không tải tự động được, phải tự làm
- **Cần tài khoản:** KPMG Football Benchmark, Brand Finance bản đầy đủ, Capology.
- **Không cho phép tải tự động:** Transfermarkt, Social Blade, Forbes.
- **Báo cáo tài chính từng CLB:** Companies House (CLB Anh), mục Investor Relations trên trang của CLB niêm yết.
- **Thương vụ mua bán CLB:** tổng hợp từ Reuters, The Athletic và Wikipedia vào `data/raw/manual/deals_manual.csv`.

## Lưu ý khi dùng
- **Wikipedia là bản chép lại.** Trước khi đưa số liệu vào báo cáo, đối chiếu với báo cáo gốc
  (PDF Deloitte, Forbes).
- **Đơn vị tiền khác nhau:** Deloitte dùng €, Forbes dùng US$, Premier League dùng £. Quy đổi bằng
  bảng tỷ giá ECB.
- **Năm của báo cáo không phải năm của số liệu.** Ví dụ Deloitte 2026 nói về mùa 2024/25.
