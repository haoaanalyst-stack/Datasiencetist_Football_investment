# KIỂM TRA ĐỘ ĐẦY ĐỦ CỦA DỮ LIỆU
*Kiểm tra ngày 13/12/2026, trên toàn bộ dữ liệu trong `data/raw/`*

## 1. Kết luận nhanh

| Câu hỏi | Trả lời |
|---|---|
| Đủ để chạy mô hình **cho cả 204 CLB**? | 🟢 **Đủ** cho Thành tích, Đội hình, Giải đấu, Khán giả, Chuyển nhượng. Có 14 mùa liên tục (2012/13 → 2025/26) |
| Đủ dữ liệu **tài chính thật**? | 🟡 **Chỉ cho nhóm CLB lớn.** Mỗi mùa có doanh thu của khoảng 30 CLB, tức khoảng 14% số CLB trong mô hình. Chưa có lương, lợi nhuận, nợ |
| Đủ **8 khía cạnh** cần phân tích? | 🔴 **Chưa.** Còn thiếu thương hiệu, mạng xã hội, sở hữu (ngoài CLB Anh), thương vụ mua bán CLB, án phạt tài chính |

**Hệ quả cho mô hình:** dữ liệu hiện có chỉ đủ cho một **mô hình 2 tầng**.
- **Tầng 1:** chấm cả 204 CLB bằng các trụ cột đã đủ dữ liệu.
- **Tầng 2:** chấm sâu khoảng 30–50 CLB lớn, có thêm tài chính và định giá.

---

## 2. Kiểm kê từng nguồn

| Nguồn | Phạm vi | Độ đầy đủ | Vấn đề phát hiện |
|---|---|---|---|
| **Transfermarkt: trận đấu, xếp hạng** | 12 giải, 2012/13 → 2025/26, 204–211 CLB/mùa | 🟢 Đủ trận ở mọi giải-mùa | Đan Mạch và Scotland đá 3 vòng nên số trận nhiều hơn bình thường, đúng thể thức. Pháp và Hà Lan mùa 2019/20 thiếu trận do COVID huỷ giải, cũng là thật |
| **Transfermarkt: appearances** *(mới thêm)* | 07/2012 → 06/2026 | 🟢 99–100% trận giải VĐQG có dữ liệu cầu thủ | File 198 MB, không đẩy lên GitHub được |
| **Transfermarkt: định giá cầu thủ** | 2004 → 06/2026 | 🟢 Đủ để tính giá trị đội hình mọi mùa | Là định giá ước tính, không phải giá giao dịch |
| **Transfermarkt: chuyển nhượng** | 2012 → 2026 | 🟡 | 35% giao dịch trống phí, 55% có phí bằng 0 (tự do, cho mượn) |
| **Transfermarkt: cầu thủ** | Ảnh chụp hiện tại | 🟡 | Hợp đồng trống 37% và nhiều ngày đã cũ. Số trận khoác áo đội tuyển trống 61% |
| **Transfermarkt: khán giả** | Theo trận | 🟢 94–99% mỗi mùa | Mùa 2019/20 chỉ có 81%, mùa 2020/21 chỉ có 9% (COVID) |
| **football-data.co.uk** | 11 giải, 2012/13 → 2026/27 (đang đá), 49.864 trận | 🟢 Đủ trận, tỷ lệ cược 100% | ⚠️ Cột `Div` trống ở 8.864 dòng do lỗi ký tự đầu file. **Dùng cột `League`**, cột này đủ 100%. Không có Đan Mạch |
| **Giá cổ phiếu** | 14 CLB và chỉ số STOXX 600, 2012 → 12/2026 | 🟢 Không thiếu ngày giao dịch | Chỉ có giá, không có số cổ phiếu nên chưa tính được vốn hoá |
| **Tỷ giá ECB** | EUR/GBP, TRY, DKK, USD, 2012 → 12/2026 | 🟢 Đủ | |
| **Deloitte Money League** (bảng Wikipedia + PDF gốc) | Top 20–30 CLB, 2005/06 → 2024/25 | 🟡 Khoảng 30 CLB mỗi mùa | Bảng Wikipedia chỉ **2 mùa gần nhất** chia doanh thu theo nguồn. Các mùa trước chỉ có tổng, phần chia theo nguồn phải lấy từ PDF |
| **Forbes định giá** (Wikipedia) | Top 20–30 CLB, 2007 → 2026 | 🟡 | Thiếu năm 2020. Đơn vị USD |
| **Tiền bản quyền Premier League** | Chỉ mùa 2024/25 | 🟡 1 mùa, 1 giải | |
| **Chủ sở hữu** (Wikipedia) | CLB Anh và 25 ví dụ sở hữu nhiều CLB | 🔴 Chỉ có nước Anh | |
| **Hệ số UEFA** (Wikipedia) | Chỉ bảng hiện tại | 🔴 Không có lịch sử | Có thể thay bằng số trận cúp châu Âu tự tính |
| **Brand Finance 2026** | PDF bản xem trước | 🔴 1 năm, chưa trích ra bảng | |
| **Báo cáo UEFA, báo cáo năm Premier League** | PDF | 🟡 Số liệu tổng theo giải, ít số liệu riêng từng CLB | Dùng làm bối cảnh và trích dẫn |
| **`manual/finance_manual.csv`** | | 🔴 **0 dòng** | Chưa nhập gì |
| **Elo (ClubElo)** | | 🔴 Chưa có | Máy chủ không phản hồi khi tải |

---

## 3. Dữ liệu tài chính khớp được bao nhiêu CLB?

Mình đã ghép tự động tên CLB trong bảng Deloitte với tên CLB trong mô hình. Kết quả:

| Mùa | CLB trong Deloitte | Khớp với CLB trong mô hình | % số CLB trong mô hình |
|---|---|---|---|
| 2012/13 → 2024/25 | 30–32 mỗi mùa | 29–31 mỗi mùa | **14–15%** |

- Chỉ 3 CLB không khớp: Corinthians, Flamengo, Zenit. Đây là CLB ngoài 12 giải nên đúng là không có trong mô hình.
- **Mùa 2025/26: 50/204 CLB từng xuất hiện trong Deloitte ít nhất 1 lần, và 36 CLB từng có trong Forbes.**

Chia theo giải, số CLB từng có trong Deloitte trên tổng số CLB của giải:

| Giải | Số CLB | Giải | Số CLB |
|---|---|---|---|
| Premier League | 18/20 | Ligue 1 | 3/18 |
| Serie A | 8/20 | Süper Lig | 3/18 |
| Bundesliga | 7/18 | Bồ Đào Nha, Scotland | 2 mỗi giải |
| La Liga | 6/20 | Hà Lan | 1/18 |
| | | **Bỉ, Hy Lạp, Đan Mạch** | **0** |

👉 **Không thể đưa tài chính thật vào chấm điểm cho cả 204 CLB.** Nếu đưa vào thì CLB nhỏ bị
thiếu dữ liệu hàng loạt. Tài chính thật chỉ dùng được cho nhóm khoảng 30–50 CLB lớn.

Bảng ghép tên đã được kiểm tra và chốt ở `data/processed/ten_clb_ghep.csv`. Các tên dễ nhầm như
Inter, Roma, Lazio, Lyon, Marseille, Ajax được ghép tay. Các CLB MLS như Inter Miami bị loại để
không ghép nhầm.

---

## 4. Đối chiếu với 8 khía cạnh cần phân tích

| Khía cạnh | Trước khi tải thêm | **Hiện tại** | Còn thiếu |
|---|---|---|---|
| Thành tích & đội hình | 🟢 ~75% | 🟢 **~90%** (đã có appearances) | Lịch sử thời hạn hợp đồng |
| Giải đấu | 🟡 ~40% | 🟡 **~50%** (thêm tiền PL 2024/25, báo cáo UEFA) | Tiền bản quyền các giải khác và các mùa khác |
| Người hâm mộ | 🟡 ~25% | 🟡 **~25%** (không đổi) | Mạng xã hội, Google Trends, độ tuổi và quốc gia của fan |
| Rủi ro & quy định | 🟡 ~20% | 🟡 **~30%** (thêm tỷ giá) | Án phạt luật tài chính UEFA, lương/doanh thu |
| Ban điều hành | 🔴 ~15% | 🔴 **~20%** (thêm chủ sở hữu CLB Anh) | Chủ sở hữu ngoài nước Anh, ban lãnh đạo |
| Tài chính CLB | 🔴 ~10% | 🟡 **~35%** (doanh thu 30 CLB/mùa, 13 mùa) | Lương, lợi nhuận, nợ. Doanh thu CLB nhỏ |
| Thương hiệu & hình ảnh | 🔴 ~5% | 🔴 **~10%** (Brand Finance 2026, chưa trích) | Nhà tài trợ, sentiment báo chí, nhiều năm Brand Finance |
| Khả năng thoái vốn | 🔴 ~10% | 🟡 **~25%** (thêm định giá Forbes 20 năm) | Danh sách thương vụ mua bán CLB |

*Phần trăm là ước lượng mức độ trả lời được câu hỏi của từng khía cạnh, không phải con số đo chính xác.*

---

## 5. Việc cần làm để đủ dữ liệu, xếp theo mức ưu tiên

| # | Việc | Cách làm | Công sức |
|---|---|---|---|
| 1 | Doanh thu theo nguồn các mùa 2012–2022 | Trích từ 9 PDF Deloitte đã tải (`scripts/05_pdf_tables.py` hoặc nhập tay) | ~3 giờ |
| 2 | Lương, lợi nhuận, nợ của khoảng 30 CLB lớn | Nhập tay từ báo cáo thường niên CLB, Companies House | ~1–2 ngày |
| 3 | Thương vụ mua bán CLB 2015–2026 | Nhập tay vào `deals_manual.csv` từ tin tức và Wikipedia | ~1 ngày |
| 4 | Chủ sở hữu CLB ngoài nước Anh | Nhập tay từ Wikipedia (mục Owner) | ~4 giờ |
| 5 | Elo | Thử tải lại `api.clubelo.com` | 10 phút nếu máy chủ hoạt động |
| 6 | Google Trends | Tải tay CSV, 5 CLB mỗi lần | ~2 giờ |
| 7 | Brand Finance | Trích bảng top 50 từ PDF đã tải | ~1 giờ |

**Gợi ý:** không cần chờ đủ tất cả mới làm mô hình. Tầng 1 (204 CLB) đã chạy được ngay. Việc
#1 và #3 là đáng làm nhất, vì chúng nâng chất lượng Tầng 2 (tài chính và định giá) nhiều nhất.
