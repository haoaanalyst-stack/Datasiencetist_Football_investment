# KẾ HOẠCH XÂY DỰNG MÔ HÌNH FIPS (phiên bản 2)
*Mô hình chọn CLB bóng đá châu Âu để đầu tư. **Một người làm, cùng Claude.** Đánh dấu [x] khi xong.*

---

## 1. Mô hình cuối cùng sẽ trông như thế nào

### Người dùng nhập
| Đầu vào | Ví dụ | Ý nghĩa |
|---|---|---|
| **Kỳ hạn** | 3 năm | Định nắm giữ bao lâu |
| **Khẩu vị rủi ro** | Thận trọng / Cân bằng / Mạo hiểm | Chấp nhận lỗ đến đâu để đổi lấy lãi cao |
| **Ngân sách** | Dưới 300 triệu € | Mua được CLB cỡ nào |
| *(tuỳ chọn)* Giải ưu tiên | Bundesliga | Muốn khoanh vùng thị trường |

### Mô hình trả về
- **Top CLB phù hợp**, mỗi CLB kèm:
  - Điểm chất lượng (0–100) và điểm mạnh, điểm yếu.
  - **Đắt hay rẻ** so với giá trị hợp lý.
  - **Xác suất lỗ**, lợi nhuận trung vị, kịch bản xấu.
  - **Lý do** được chọn.

### Cách mô hình ra quyết định: phễu 5 lớp

```mermaid
flowchart TD
    A[204 CLB, 12 giải] --> L1["Lớp 1. LỌC<br/>Bỏ CLB ngoài ngân sách,<br/>rủi ro xuống hạng cao, thiếu dữ liệu"]
    L1 --> L2["Lớp 2. CHẤT LƯỢNG<br/>Điểm 8 khía cạnh, 0-100"]
    L2 --> L3["Lớp 3. TIỀM NĂNG<br/>Dự báo tăng giá trị sau h năm<br/>+ kịch bản xấu"]
    L3 --> L4["Lớp 4. ĐỊNH GIÁ<br/>Đắt hay rẻ so với giá trị hợp lý"]
    L4 --> L5["Lớp 5. RỦI RO<br/>Mô phỏng 10.000 kịch bản<br/>→ xác suất lỗ"]
    L5 --> R[Điểm cuối theo khẩu vị<br/>→ danh sách khuyến nghị + lý do]
```

**Vì sao làm dạng phễu thay vì một điểm tổng duy nhất:** mỗi lớp trả lời một câu hỏi riêng mà nhà
đầu tư thật sẽ hỏi: *mua được không, có tốt không, có lên giá không, có rẻ không, lỗ thì sao*. Nhờ vậy
mỗi lớp kiểm chứng được riêng, và khi giải thích vì sao CLB X đứng đầu thì chỉ được ra lớp nào đóng góp.

### Hiện có gì
| Lớp | Hiện trạng |
|---|---|
| 1. Lọc | 🟡 Mới lọc theo phân khúc giá. Chưa có xác suất xuống hạng |
| 2. Chất lượng | ✅ Có 7/8 khía cạnh. Thiếu Thương hiệu |
| 3. Tiềm năng | ✅ Có hồi quy phân vị theo kỳ hạn. Mới thử 1 loại mô hình |
| 4. Định giá | 🟡 Có EV/doanh thu cho khoảng 30 CLB. Chưa có "giá trị hợp lý" |
| 5. Rủi ro | 🟡 Có bảng lịch sử theo nhóm. Chưa mô phỏng |
| Kết hợp, khẩu vị | ❌ Chưa có |

---

## 2. Cách chúng ta làm cùng nhau

| # | Ai | Việc |
|---|---|---|
| 1 | Bạn | Gõ *"làm bước 2.3"* |
| 2 | Claude | Giải thích bước đó, **nêu các lựa chọn kèm ý kiến và lý do**, hỏi bạn |
| 3 | Bạn | Chọn hoặc nêu ý kiến khác |
| 4 | Claude | Viết code, chạy, cho xem kết quả |
| 5 | Bạn | Đọc kết quả, **viết 1–2 câu nhận xét**. Claude góp ý |
| 6 | Bạn | Đánh dấu [x], đẩy lên GitHub |

---

## 3. Các quyết định thiết kế cần chốt trước (Giai đoạn 0)

✅ **Đã chốt ngày 16/12/2026: theo đúng cả 6 đề xuất bên dưới.**

| # | Câu hỏi | Các lựa chọn | Claude đề xuất | Vì sao |
|---|---|---|---|---|
| [x] **Q1** | Nhà đầu tư mua gì? | (a) Mua cổ phần chi phối CLB, (b) Mua cổ phiếu trên sàn | **(a)** | Chỉ 14/204 CLB niêm yết. Các thương vụ thật (Chelsea, Man Utd, Milan) đều là mua cổ phần |
| [x] **Q2** | Đo "đầu tư thành công" bằng gì? | (a) Giá trị đội hình tăng, (b) Giá trị Forbes tăng, (c) Cả hai | **(c): (a) là chính, (b) để kiểm tra** | (a) có cho mọi CLB, mọi mùa, nên đủ dữ liệu để học. (b) đúng là giá trị doanh nghiệp nhưng chỉ có cho khoảng 20 CLB/năm |
| [x] **Q3** | Phạm vi | (a) Giữ 12 giải, (b) Thêm giải hạng 2 (Championship...) | **(a)** | Giải hạng 2 thiếu dữ liệu khán giả và tài chính. Thêm vào chỉ làm nhiễu |
| [x] **Q4** | Kết hợp các lớp thế nào? | (a) Phễu: lọc rồi xếp hạng, (b) Một điểm tổng có trọng số | **(a) phễu, với điểm cuối đổi trọng số theo khẩu vị** | Dễ giải thích. Lọc rủi ro trước tránh được trường hợp CLB điểm cao nhưng sắp xuống hạng |
| [x] **Q5** | Mô hình dự báo | (a) Mô hình đơn giản, dễ giải thích, (b) Mô hình phức tạp (XGBoost) | **Thử cả hai, chọn theo kiểm chứng. Nếu chênh nhỏ thì chọn (a)** | Nhà đầu tư và giảng viên cần hiểu vì sao. Phức tạp chỉ đáng khi tốt hơn rõ rệt |
| [x] **Q6** | Ngân sách đo bằng gì? | (a) Giá trị đội hình, (b) Giá ước tính của CLB (lớp 4) | **(b), khi lớp 4 xong. Tạm thời dùng (a)** | Giá mua CLB thường gấp 1,5–4 lần giá trị đội hình. Dùng (a) sẽ đánh giá thấp số vốn cần có |

---

## 4. Kế hoạch chi tiết

Ký hiệu: ⭐ quan trọng nhất · ⬜ chưa làm · 🟡 đang làm · ✅ xong

### GIAI ĐOẠN 1: Dữ liệu nền vững (6 giờ)
*Mục tiêu: dữ liệu đúng và không "nhìn trước tương lai". Mô hình sai từ đây thì mọi lớp sau đều sai.*

| Bước | Việc | Xong khi |
|---|---|---|
| [x] 1.1 | **Sửa 9 dòng doanh thu Deloitte bị lệch.** Claude đã tìm ra số đúng (`deloitte_sua_tay.csv`). Bạn mở PDF đối chiếu, xác nhận | 108/108 dòng khớp |
| [x] 1.2 | **Kiểm tra rò rỉ thời gian**: mỗi chỉ số của mùa s chỉ được dùng dữ liệu trước 30/6 năm s+1. Viết hàm kiểm tra tự động | Không chỉ số nào vi phạm |
| [x] 1.3 | **Kiểm tra ghép tên CLB** giữa Transfermarkt, Deloitte, Forbes, football-data. Liệt kê CLB chưa ghép được | Danh sách sót = 0 hoặc có lý do |
| [x] 1.4 | **Từ điển biến**: tên, ý nghĩa, công thức, nguồn, hướng (↑/↓), tỷ lệ trống | File `data/TU_DIEN_BIEN.md` (tạo bằng `scripts/tao_tu_dien_bien.py`) |

### GIAI ĐOẠN 2: Bộ chỉ số đủ 8 khía cạnh (16 giờ)
*Mục tiêu: mỗi khía cạnh có chỉ số đo được, và **chỉ giữ chỉ số thật sự có ích**.*

**Bộ chỉ số dự kiến** (✅ có · ➕ thêm mới):

| Khía cạnh | Chỉ số |
|---|---|
| Tài chính | ✅ lãi/lỗ chuyển nhượng · ✅ doanh thu, cơ cấu doanh thu (CLB lớn) · ➕ lương/doanh thu theo giải (UEFA ECFIL) |
| Thành tích & đội hình | ✅ điểm/trận, xu hướng, cúp châu Âu, giá trị, tuổi, % cầu thủ trẻ · ➕ **hệ số Elo** · ➕ phụ thuộc ngôi sao theo phút thi đấu và bàn thắng |
| Giải đấu | ✅ độ giàu của giải, rủi ro xuống hạng quá khứ · ➕ mức cạnh tranh (số nhà vô địch khác nhau, chênh điểm) |
| Người hâm mộ | ✅ khán giả, % lấp đầy, tăng trưởng |
| **Thương hiệu** | ➕ ⭐ **lượt xem Wikipedia tiếng Anh + tiếng Việt** (từ 2015): quy mô toàn cầu, đà tăng, sức hút tại Việt Nam (chốt 17/12/2026) |
| Ban điều hành | ✅ số lần thay HLV, hiệu quả chi tiêu · ➕ ổn định giám đốc thể thao (nếu đủ dữ liệu) |
| Rủi ro & quy định | ✅ phụ thuộc 3 cầu thủ đắt nhất, biến động phong độ · ➕ rủi ro tỷ giá (GBP, TRY, DKK) |
| Khả năng thoái vốn | ✅ EV/doanh thu (CLB lớn) · ➕ thương vụ mua bán CLB thật (nhập tay) |

| Bước | Việc | Xong khi |
|---|---|---|
| [x] 2.1 | ⭐ Tải **lượt xem Wikipedia** của 204 CLB (API miễn phí của Wikimedia), tạo trụ cột Thương hiệu | Trụ cột P8 trong bảng |
| [x] 2.2 | ⭐ Tính **hệ số Elo** cho mọi đội từ kết quả trận đấu 2012–2026 | Elo cuối mỗi mùa cho mọi CLB |
| [x] 2.3 | Chỉ số từ `appearances.csv`: phụ thuộc ngôi sao theo phút thi đấu và bàn thắng, số phút của cầu thủ trẻ | 2–3 chỉ số mới |
| [x] 2.4 | Mức cạnh tranh giải, rủi ro tỷ giá, lương/doanh thu theo giải | Chỉ số mới |
| [x] 2.5 | ⭐ **Sàng lọc chỉ số**: đo khả năng dự báo của **từng** chỉ số (tương quan với tăng giá trị h năm sau, ổn định qua các mùa không). Bỏ chỉ số vô dụng, bỏ chỉ số trùng nhau (tương quan > 0,85) | Bảng "giữ / bỏ / lý do" cho mọi chỉ số |

### GIAI ĐOẠN 3: Lớp 2, chấm điểm chất lượng (8 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [x] 3.1 | Chấm lại 8 trụ cột với bộ chỉ số mới | Bảng điểm phiên bản 2 |
| [x] 3.2 | So sánh 4 cách đặt trọng số: **bằng nhau, Entropy, học từ dữ liệu, theo kỳ hạn** | Bảng so sánh, chọn 1 cách |
| [x] 3.3 | **Ablation**: bỏ lần lượt từng trụ cột xem kết quả giảm bao nhiêu | Biết trụ cột nào quan trọng |
| [x] 3.4 | **Độ nhạy**: thay trọng số ±20%, top 10 thay đổi bao nhiêu | Kết luận có vững không |

### GIAI ĐOẠN 4: Lớp 3, dự báo tiềm năng theo kỳ hạn (12 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [x] 4.1 | Dựng bộ dữ liệu học: đầu vào là chỉ số mùa s, kết quả là tăng giá trị sau h = 1–5 năm | Bảng học cho 5 kỳ hạn |
| [ ] 4.2 | So sánh mô hình: hồi quy phân vị (hiện có), Ridge, Random Forest, XGBoost/LightGBM phân vị. Kiểm chứng "đi tới" theo thời gian | Bảng Spearman, chênh lệch top/bottom, sai số |
| [ ] 4.3 | **Hiệu chỉnh**: con số dự báo có khớp thực tế không. Nếu lệch thì quy về kết quả lịch sử theo nhóm (như đã làm) | Biểu đồ dự báo vs thực tế |
| [ ] 4.4 | **Giải thích** mô hình được chọn (SHAP hoặc đóng góp từng trụ cột): vì sao CLB X đứng đầu | Mỗi CLB có 3 lý do chính |
| [ ] 4.5 | *(Tuỳ chọn)* **Phân cụm CLB** thành các "chân dung" để kiểm tra mô hình có thiên vị một kiểu CLB không | Bảng cụm + nhận xét |

### GIAI ĐOẠN 5: Lớp 1 và 5, rủi ro (10 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [ ] 5.1 | ⭐ **Mô phỏng mùa giải** từ Elo (10.000 lần), ra **xác suất xuống hạng** và xác suất vào cúp châu Âu | Cột xác suất cho 204 CLB |
| [ ] 5.2 | Kiểm tra mô phỏng trên quá khứ: CLB được dự báo 30% xuống hạng có thật sự xuống khoảng 30% số lần không | Biểu đồ hiệu chỉnh |
| [ ] 5.3 | ⭐ **Mô phỏng Monte Carlo lợi nhuận**: kết hợp tiềm năng (lớp 3) và xuống hạng (5.1) → xác suất lỗ, trung vị, kịch bản xấu 10% | Phân phối lợi nhuận mỗi CLB |
| [ ] 5.4 | *(Cho 14 CLB niêm yết)* Độ biến động, beta cổ phiếu, để đối chiếu với rủi ro mô hình ước tính | Bảng so sánh |

### GIAI ĐOẠN 6: Lớp 4, định giá (10 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [ ] 6.1 | ⭐ **Mô hình giá trị hợp lý**: hồi quy log giá trị Forbes theo doanh thu, người hâm mộ, thương hiệu, giải, thành tích (khoảng 30 CLB × 15 năm) | Hệ số + R² + kiểm chứng |
| [ ] 6.2 | **Mở rộng cho mọi CLB**: giá ước tính = giá trị đội hình × hệ số giá trung bình theo giải và quy mô (học từ CLB có Forbes và thương vụ thật) | Giá ước tính cho 204 CLB |
| [ ] 6.3 | **Mức đắt/rẻ** = giá thực tế so với giá trị hợp lý. Vẽ **ma trận Chất lượng × Định giá** | Biểu đồ 4 ô |
| [ ] 6.4 | Kiểm chứng bằng **thương vụ thật** (Chelsea 2022, Man Utd 2024, Milan...): giá mua so với giá mô hình ước tính | Bảng sai lệch |

### GIAI ĐOẠN 7: Kết hợp, ra quyết định (8 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [ ] 7.1 | Ghép 5 lớp thành phễu. Điểm cuối = trọng số theo khẩu vị. Ví dụ: Thận trọng thì rủi ro 40%, tiềm năng 20%. Mạo hiểm thì ngược lại | Hàm `khuyen_nghi(ky_han, khau_vi, ngan_sach)` |
| [ ] 7.2 | Cập nhật `goi_y_dau_tu.py`: hỏi thêm khẩu vị và ngân sách, in lý do cho từng CLB | Công cụ chạy được |
| [ ] 7.3 | Thẻ phân tích cho mỗi CLB được gợi ý: điểm 8 khía cạnh, đắt/rẻ, xác suất lỗ, 3 lý do | Xuất được thẻ |

### GIAI ĐOẠN 8: Kiểm chứng toàn hệ thống (10 giờ)
*Đây là phần chứng minh mô hình có giá trị.*

| Bước | Việc | Xong khi |
|---|---|---|
| [ ] 8.1 | ⭐ **Backtest cả phễu**: đóng vai nhà đầu tư ở 2015, 2017, 2019, 2021, chỉ dùng dữ liệu lúc đó, chọn top 5, xem kết quả thật | Bảng lợi nhuận danh mục theo năm |
| [ ] 8.2 | ⭐ **So với chiến lược ngây thơ**: mua CLB đắt nhất, nhiều điểm nhất mùa trước, tăng giá mạnh nhất, chọn ngẫu nhiên (1.000 lần) | Bảng xếp hạng chiến lược |
| [ ] 8.3 | **Độ vững**: tách theo giải, trước/sau COVID, bỏ CLB xuống hạng | Bảng kết quả từng nhóm |
| [ ] 8.4 | **Khoảng tin cậy** cho thứ hạng bằng bootstrap | "CLB X hạng 1–6 với 90% tin cậy" |
| [ ] 8.5 | Ghi **giới hạn** trung thực: mô hình làm tốt gì, không làm được gì | Danh sách giới hạn |

### GIAI ĐOẠN 9: Sản phẩm và trình bày (14 giờ)

| Bước | Việc | Xong khi |
|---|---|---|
| [ ] 9.1 | Chốt bảng xếp hạng 2025/26, đẩy lên GitHub kèm ngày (**"dự báo đóng băng"**) | Có trên GitHub |
| [ ] 9.2 | **Case study 3 CLB**: bạn viết, Claude cung cấp số liệu | 3 bài phân tích |
| [ ] 9.3 | *(Nên có)* **Dashboard**: chọn kỳ hạn, khẩu vị, ngân sách → danh sách + thẻ CLB | `streamlit run app/app.py` chạy được |
| [ ] 9.4 | Báo cáo, slide, danh sách câu hỏi khó | Bản hoàn chỉnh |
| [ ] 9.5 | Chạy lại toàn bộ từ đầu trên máy sạch | Không lỗi |

---

## 5. Tổng thời gian và thứ tự

| GĐ | Nội dung | Giờ | Phụ thuộc vào |
|---|---|---|---|
| 0 | Chốt 6 quyết định thiết kế ✅ | 1 | |
| 1 | Dữ liệu nền vững | 6 | |
| 2 | Bộ chỉ số 8 khía cạnh | 16 | 1 |
| 3 | Lớp chất lượng | 8 | 2 |
| 4 | Lớp tiềm năng | 12 | 3 |
| 5 | Lớp rủi ro | 10 | 2.2 (Elo), 4 |
| 6 | Lớp định giá | 10 | 2 (làm song song với 4–5 được) |
| 7 | Kết hợp | 8 | 3–6 |
| 8 | Kiểm chứng | 10 | 7 |
| 9 | Sản phẩm, trình bày | 14 | 8 |
| | **Tổng** | **~95 giờ** | |

### ⚡ Lịch 3 ngày (đã chọn)

Con số "giờ" ở bảng trên là sức một người tự viết code. Trong 3 ngày, **Claude viết và chạy code**, còn
**bạn đọc, quyết định và viết nhận xét**. Mỗi ngày xong trọn một phần của phễu: nếu dừng giữa chừng,
vẫn có mô hình chạy được tới đó.

| Ngày | Làm | Cuối ngày có | Phần của bạn |
|---|---|---|---|
| **1** | GĐ1 dữ liệu nền → GĐ2 đủ 5 bước (Wikipedia, Elo, appearances, cạnh tranh giải, tỷ giá, lương, sàng lọc) → GĐ3 đủ 4 bước (cả độ nhạy) | **Lớp 2 Chất lượng** đủ 8 khía cạnh | Đối chiếu PDF (1.1), duyệt danh sách chỉ số giữ/bỏ (2.5), chọn cách đặt trọng số (3.2) |
| **2** | GĐ4 dự báo tiềm năng (cả phân cụm) → GĐ5 xuống hạng, Monte Carlo, cổ phiếu 14 CLB → GĐ6 giá trị hợp lý, ma trận đắt/rẻ, thương vụ thật | **Lớp 1, 3, 4, 5** | Chọn mô hình dự báo (4.2), đặt tên các cụm CLB (4.5), nhận xét ma trận đắt/rẻ (6.3) |
| **3** | GĐ7 ghép phễu + công cụ mới → GĐ8 kiểm chứng (cả khoảng tin cậy) → GĐ9 bảng xếp hạng, case study, **dashboard**, báo cáo và slide | **Mô hình hoàn chỉnh + bằng chứng + demo** | Chọn trọng số khẩu vị (7.1), viết 3 case study (9.2), đọc lại báo cáo |

✅ **Làm bản ĐẦY ĐỦ, không bỏ bước nào** (chốt ngày 17/12/2026), để lấy điểm tối đa. Cả 7 bước trước đây
xếp vào loại "làm đẹp" (2.4, 3.4, 4.5, 5.4, 6.4, 8.4, 9.3) đều được làm.

⚠️ **Rủi ro duy nhất của lịch 3 ngày:** làm nhanh thì bạn dễ không hiểu hết mô hình của chính mình.
Vì vậy ở mỗi điểm quyết định, Claude vẫn dừng lại giải thích và hỏi bạn. Cuối mỗi ngày dành 30 phút
để bạn tự kể lại bằng lời những gì đã làm.

💡 **Mẹo cho lịch 3 ngày:**
- **Cuối mỗi ngày đẩy lên GitHub** và ghi 1 dòng vào bảng tiến độ (mục 7).
- **Cuối mỗi ngày ghi nhanh phần báo cáo** cho lớp vừa xong, khi còn nhớ rõ. Dồn hết sang ngày 3 sẽ rất nặng.

---

## 6. Đối chiếu với yêu cầu môn học (để không sót điểm)

Kế hoạch xoay quanh mô hình, nhưng vẫn phủ đủ nội dung môn học:

| Nội dung môn | Nằm ở bước |
|---|---|
| Xử lý dữ liệu bằng Pandas | GĐ1, GĐ2 |
| Trực quan hoá, khám phá | 2.5, 3.3, 4.3, 5.2, 6.3, 8.1 (mỗi bước đều có biểu đồ) |
| Machine Learning | 4.2–4.5, 6.1 |
| Chuỗi thời gian | 2.2 (Elo theo thời gian), 5.1, 5.4 |
| Dữ liệu bảng (panel) | Toàn bộ dữ liệu CLB × mùa; 6.1 có thể làm Fixed Effects |

---

## 7. Theo dõi tiến độ

| Ngày | Bước đã xong | Ghi chú / vấn đề |
|---|---|---|
| 16/12/2026 | Tìm ra số đúng cho 9 dòng Deloitte (1.1) | 6 dòng do máy lấy nhầm số khác trên trang, 2 dòng do tên "Schalke 04", 1 dòng (Dortmund) máy đọc đúng nhưng Wikipedia ghi tổng khác PDF |
| 17/12/2026 | 1.2 kiểm tra rò rỉ (`model/kiem_tra_ro_ri.py`: 6/6 đạt) | Sửa 3 lỗi: chuyển nhượng ghi sai mùa, ngày chốt mùa COVID 2019/20 → 31/8/2020, % lấp đầy sân dùng trận đông nhất của chính mùa thay cho sức chứa hiện tại. Kết quả kiểm chứng gần như không đổi (Spearman 0,31 → 0,30), top 10 giữ nguyên → mô hình cũ không bị "đẹp giả" |
| 17/12/2026 | 1.1 xong: 9 dòng sửa tay đưa vào `scripts/trich_deloitte_pdf.py` (đọc từ `deloitte_sua_tay.csv`), 108/108 dòng khớp PDF; ảnh đối chiếu trong `outputs/doi_chieu_deloitte/` | Dortmund 2018/19: Wikipedia ghi 371.7, PDF ghi 377.1 → tin PDF |
| 17/12/2026 | 1.3 xong: 58 tên ghép được (48 tự động, 10 ghép tay, đã soát từng tên), 11 tên ngoài 12 giải (MLS, Brazil, Nga) bỏ có lý do, 0 tên sót | Bỏ 1 dòng trống trong bảng Deloitte 2021/22 |
| 17/12/2026 | 1.4 xong → **xong Giai đoạn 1**. `data/TU_DIEN_BIEN.md`: 44 cột bảng CLB × mùa + 12 cột Tầng 2, tỷ lệ trống và min/trung vị/max tính tự động | Phát hiện: 55/2.500 trường hợp (2%) giá trị đội hình mất > 80% sau 2 mùa (Vitesse, Salernitana...) do CLB rớt xuống giải dưới, ít cầu thủ được định giá → xử lý ở bước 4.1 |
| 17/12/2026 | 2.2 xong: `model/elo.py`, Elo cho mọi CLB qua 69.106 trận (giải VĐQG + cúp châu Âu). Đoán đúng đội thắng 69,5%, log-loss 0,996 (đoán mò: 1,067) | Top Elo 2025/26: Bayern, Arsenal, Barcelona, PSG, Real Madrid |
| 17/12/2026 | 2.1 đang tải: đổi sang **tiếng Anh + tiếng Việt** theo ý bạn (Wikipedia giới hạn tốc độ, tải đủ 10 ngôn ngữ mất ~6 giờ) | |
| 17/12/2026 | 2.3 xong: `model/ra_san.py`, 3 chỉ số (bàn thắng phụ thuộc 1 người, % phút cầu thủ U23, % phút của người cũ). 21 CLB-mùa thiếu đội hình ra sân (độ phủ < 80%) để trống | vd. Atlético 2014/15 chỉ có vài trận trong dữ liệu |
| 17/12/2026 | 2.4 xong: `model/giai_dau.py`, độ đồng đều giải, số nhà vô địch 5 mùa, biến động và mất giá tỷ giá (GBP, TRY, DKK so với €). Lương/doanh thu theo giải: báo cáo UEFA chỉ có 2–3 mùa gần nhất, không đủ để kiểm chứng quá khứ -> chỉ dùng để mô tả, không đưa vào điểm | Lira Thổ Nhĩ Kỳ mất ~63% giá trị so với € trong 3 năm tới 06/2026 |
| 17/12/2026 | 2.5 xong (trừ Thương hiệu, chờ tải Wikipedia): bạn duyệt danh sách giữ/bỏ. Bỏ ppg (trùng), chuyển nhượng ròng, biến động phong độ, độ đồng đều giải, bàn thắng phụ thuộc 1 người, số nhà vô địch; phụ thuộc ngôi sao chuyển sang lớp Rủi ro | Biến động tỷ giá đảo chiều ở giai đoạn thử nhưng vẫn giữ theo luật (không sửa sau khi xem đề thi) |
| 17/12/2026 | 3.1 (chưa có Thương hiệu): `model/so_sanh_ban_diem.py`. Spearman giai đoạn học 0,468 → 0,510; **giai đoạn thử 0,299 → 0,281** (gần như bằng). Top 10 giữ 7/10 | Bản 2 tốt hơn ở giai đoạn học là do tự chọn chỉ số; ở giai đoạn thử không hơn. Trụ cột yếu ở giai đoạn thử: Tỷ giá 0,04, Đội hình 0,13 → để 3.2 (trọng số) và 3.3 (ablation) xử lý |
| 17/12/2026 | Bạn chốt giữ bản 2. 3.2 đã chạy (`model/trong_so.py`, walk-forward, chưa có Thương hiệu): Spearman TB 3 kỳ hạn: bằng nhau 0,279; Entropy 0,268; học từ dữ liệu 0,288; theo kỳ hạn 0,291. Chờ bạn chọn | Học từ dữ liệu hơn bằng nhau ở 13/15 mùa thử; tự hạ trọng số Tỷ giá xuống ~5% |
| 18/12/2026 | Bạn chốt trọng số **Học từ dữ liệu**. Đã đưa vào mô hình chính: `scoring.data_weights` + `walk_forward_fips`; `run_model.py` dùng làm FIPS chính, giữ FIPS_bang_nhau để so | |
| 18/12/2026 | 3.3 (`model/do_vung.py`): bỏ Thành tích làm dự báo giảm mạnh nhất (−0,045); bỏ Giải đấu (+0,010 / +0,017) hoặc Tỷ giá (+0,006 / +0,005) lại tăng nhẹ. Chờ bạn quyết | Chênh lệch nhỏ, cùng chiều ở cả 2 giai đoạn |
| 18/12/2026 | 3.4 xong: đổi từng trọng số ±20% → top 10 giữ 10/10; 1.000 lần đổi ngẫu nhiên → TB 9,7/10, tệ nhất 9/10 | Xếp hạng rất vững; Lyon (hạng 10) ở ranh giới, vào top 10 ở 79% số lần |
| 18/12/2026 | Bạn chốt: **Tỷ giá chuyển sang lớp Rủi ro**, giữ Giải đấu. Còn 6 trụ cột (+ Thương hiệu sắp thêm làm P7; Tầng 2 trở lại P8, P9). Chạy lại: Spearman giai đoạn 2019–23 = 0,295 (trước 0,289). Độ nhạy: TB giữ 9,4/10 top 10, tệ nhất 8/10 | Top 10: Stuttgart, Leipzig, Frankfurt, Brugge, Lens, Dortmund, Porto, Bournemouth, Bayern, Benfica (Benfica ở ranh giới, 60%) |
| 18/12/2026 | Wikipedia tiếng Anh + Việt tải xong (377 CLB, 768 trang). **Phát hiện lỗi đổi tên trang**: API chỉ đếm theo tên hiện tại, nhiều trang đổi tên (vd. Juventus F.C. → Juventus FC năm 2021) nên lượt xem trước đó bị thiếu. Đang tải bù lượt xem dưới tên cũ (`scripts/tai_wikipedia_ten_cu.py`); `thuong_hieu.py` tự cộng khi có file | **Tạm dừng theo yêu cầu của bạn**. Việc tiếp: tải xong tên cũ → sàng lọc 3 chỉ số Thương hiệu → thêm P7 → chạy lại 3.1–3.4 |
| 19/12/2026 | 2.1 xong: bù lượt xem dưới tên cũ (231 tên + rà lịch sử 184 bước nhảy). Sàng lọc: lượt xem tiếng Anh 0,43 và tiếng Việt 0,41 (giai đoạn học) → đạt; đà tăng lượt xem mới có 2 mùa học → chưa kết luận | Trang tiếng Việt thường được tạo muộn nên số 0 chưa chắc là không ai quan tâm |
| 19/12/2026 | Chạy lại 3.1–3.4 trên dữ liệu đã sửa ngày 18/12. Spearman 2019+ TB 3 kỳ hạn: 6 trụ cột: bằng nhau 0,278, học từ dữ liệu 0,275; 7 trụ cột (thêm Thương hiệu): 0,268 và 0,260. Chờ bạn quyết | Thương hiệu trùng ~0,7 với Người hâm mộ và Giải đấu. Trên dữ liệu mới, "học từ dữ liệu" chỉ hơn "bằng nhau" ở 3/15 lần thử (trước: 13/15) → cần xem lại quyết định 3.2 |
| 19/12/2026 | Bạn chốt: **Thương hiệu chuyển sang lớp Định giá** (`config.VALUATION_LAYER`), dùng ở 6.1. Mô hình giữ 6 trụ cột. Chạy lại 3.1–3.4: Spearman 2 năm, 2019–23: bằng nhau 0,289, học từ dữ liệu 0,285; 2016–18: 0,468 và 0,465. Đổi trọng số ngẫu nhiên ±20%: top 10 giữ TB 9,3/10. Chờ bạn chốt lại trọng số | Hai cách cho cùng 10 CLB trong top 10 (khác thứ tự), xếp hạng giống nhau 0,994 |
| 19/12/2026 | Bạn chốt lại trọng số **Bằng nhau** (`WEIGHT_METHOD`). Chạy lại toàn bộ mô hình với 6 trụ cột → **xong Giai đoạn 2 và 3**. FIPS 2019–23: 0,29; nhóm 20% cao nhất +3%, thấp nhất −40%. Rò rỉ 6/6 đạt. README và từ điển biến đã cập nhật | Danh sách AN TOÀN cho kỳ hạn 1 năm không an toàn hơn trong quá khứ (−20% so với −16%) → công cụ gợi ý đã in cảnh báo, làm lại ở lớp Rủi ro |
| 19/12/2026 | 4.1 đã dựng `model/bo_du_lieu_hoc.py` → `data/processed/bang_hoc_ky_han.csv`: 10.449 dòng CLB × mùa × kỳ hạn (1–5 năm), có cả kết quả gốc (`tang_tho`) và kết quả so cùng số cầu thủ (`tang_sua`). **Chờ bạn chọn cách xử lý** CLB rớt hạng thiếu dữ liệu đội hình | Kỳ hạn 2 năm: 88 dòng (3,9%) thiếu dữ liệu; số ca mất > 80% giảm từ 45 còn 22 sau khi sửa. CLB biến mất khỏi dữ liệu (3 dòng ở 2 năm, 19 dòng ở 5 năm) chưa có kết quả |
| 19/12/2026 | Bạn chốt cách **D** → **4.1 xong**: mục tiêu học là `tang_sua` (so cùng số cầu thủ khi CLB rớt hạng và còn < 16 cầu thủ được định giá) | Giới hạn cần ghi ở 8.5: mức lỗ của CLB rớt hạng vẫn có thể bị phóng đại một phần; CLB biến mất khỏi dữ liệu để trống. Còn chờ quyết 3 bản sửa dữ liệu ở phiên "Sửa lỗi"; nếu áp dụng thì chạy lại `bo_du_lieu_hoc.py` |
