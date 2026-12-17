# FIPS – Mô hình chấm điểm tiềm năng đầu tư CLB bóng đá châu Âu

**Câu hỏi:** Nếu muốn mua cổ phần một CLB bóng đá, nên chọn CLB nào?

**Cách trả lời:** chấm điểm mỗi CLB từ 0 đến 100 (điểm **FIPS**) dựa trên 7 trụ cột, rồi
**kiểm chứng ngược** trên dữ liệu 10 mùa giải trong quá khứ để xem điểm cao có thật sự đi
kèm với việc CLB tăng giá trị hay không.

> ⚠️ Đây là dự án phân tích dữ liệu cho mục đích học tập, **không phải khuyến nghị đầu tư thật**.

---

## ⭐ Dùng nhanh: nhập số năm đầu tư, nhận gợi ý CLB

```powershell
python goi_y_dau_tu.py
```
Máy sẽ hỏi *"Bạn muốn đầu tư trong bao nhiêu năm? (1-5)"*. Gõ một số rồi bấm Enter. Cũng có thể
gõ thẳng số năm vào lệnh, ví dụ `python goi_y_dau_tu.py 3`.

Kết quả in ra gồm 4 phần:
1. **Top 10 CLB phù hợp nhất** với kỳ hạn đó, kèm 2 điểm mạnh nhất của mỗi CLB.
2. **5 CLB an toàn nhất** trong nhóm dẫn đầu (kịch bản xấu nhẹ nhất).
3. **CLB tốt nhất theo từng mức vốn** (giá trị đội hình).
4. **Bảng lịch sử:** các CLB cùng nhóm hạng trong quá khứ thực tế tăng hay giảm bao nhiêu sau
   đúng số năm đó.

Bảng đủ 204 CLB được lưu ở `outputs/goi_y_dau_tu_<số năm>_nam.csv`.

**Cách hoạt động:** với mỗi kỳ hạn, mô hình **tự học** từ dữ liệu 2013–2025 xem trụ cột nào quan
trọng (hồi quy phân vị trên điểm 7 trụ cột). Ví dụ:
- Kỳ hạn **1 năm**: Thành tích và Hiệu quả điều hành quan trọng nhất.
- Kỳ hạn **3–5 năm**: Tài sản đội hình và Người hâm mộ quan trọng hơn.

**Vì sao không đưa ra con số % dự báo cho từng CLB?** Khi thử lại trên quá khứ, con số % mà mô hình
dự báo cho các CLB đứng đầu bị lạc quan quá mức. Ví dụ với 3 năm: dự báo +63%, thực tế khoảng −5%.
Thứ tự xếp hạng thì đúng hướng. Vì vậy công cụ chỉ đưa ra **thứ hạng**, kèm **kết quả thật của các
CLB cùng nhóm hạng trong quá khứ**.

**Giới hạn:**
- Tối đa 5 năm, vì dữ liệu Transfermarkt dừng ở mùa 2025/26.
- Kỳ hạn càng dài thì càng ít mùa để thử lại: với 5 năm chỉ có 1 mùa, nên kết quả kém chắc chắn.

---

## 1. Chạy mô hình

```powershell
pip install -r requirements.txt
```
```powershell
python model/run_model.py
```

Chạy mất khoảng 10 giây và tạo ra các file sau:

| File | Nội dung |
|---|---|
| `outputs/fips_xep_hang_2025.csv` | **Bảng xếp hạng chính**: 204 CLB mùa 2025/26, điểm tổng, điểm 7 trụ cột, phân khúc giá |
| `outputs/backtest_tom_tat.csv` | Kết quả kiểm chứng ngược, tóm tắt |
| `outputs/backtest_theo_mua.csv` | Kết quả kiểm chứng ngược chi tiết từng mùa |
| `outputs/backtest_chi_clb_tru_hang.csv` | Kiểm chứng ngược khi bỏ các CLB đã xuống hạng |
| `outputs/fips_tang2_xep_hang_2025.csv` | **Xếp hạng Tầng 2**: khoảng 30 CLB lớn, có thêm doanh thu và định giá |
| `outputs/backtest_tang2_*.csv` | Kiểm chứng ngược Tầng 2 |
| `data/processed/tai_chinh_clb_mua.csv` | Doanh thu Deloitte và định giá Forbes đã ghép theo CLB × mùa |
| `data/processed/club_season_panel.csv` | Bảng dữ liệu đã xử lý: mỗi dòng là 1 CLB × 1 mùa (2.915 dòng) |

File CSV mở trực tiếp bằng Excel, tiếng Việt hiển thị đúng.

---

## 2. Mô hình hoạt động thế nào

### Bước 1. Phạm vi
- **12 giải** có dữ liệu liên tục từ 2012: Anh, Tây Ban Nha, Ý, Đức, Pháp, Hà Lan, Bồ Đào Nha,
  Thổ Nhĩ Kỳ, Bỉ, Scotland, Hy Lạp, Đan Mạch. Không tính Nga và Ukraine vì bị cấm vận và
  chiến tranh, không phù hợp để đầu tư.
- **Nguồn dữ liệu:** Transfermarkt (`data/raw/transfermarkt`), gồm kết quả trận, định giá
  cầu thủ, chuyển nhượng, HLV và khán giả.

### Bước 2. Tính chỉ số cho từng trụ cột

| Trụ cột | Câu hỏi | Chỉ số dùng (↑ càng cao càng tốt, ↓ càng thấp càng tốt) |
|---|---|---|
| **P1. Thành tích** | Đội có mạnh và đang lên không? | Điểm/trận ↑, xu hướng điểm/trận so với 3 mùa trước ↑, vị trí trên bảng xếp hạng ↑, số trận cúp châu Âu 3 mùa ↑ |
| **P2. Tài sản đội hình** | Cầu thủ có phải tài sản đang tăng giá không? | Giá trị đội hình ↑, tăng trưởng giá trị 2 mùa ↑, % giá trị ở cầu thủ ≤ 23 tuổi ↑, tuổi trung bình ↓ |
| **P3. Sức mạnh giải đấu** | Giải có đảm bảo thu nhập không? | Giá trị đội hình trung bình của giải ↑ (đại diện cho tiền bản quyền), số mùa nằm nhóm 3 đội cuối hoặc ở giải dưới ↓ |
| **P4. Người hâm mộ** | Fan có đông và đang tăng không? | Khán giả trung bình sân nhà ↑, % lấp đầy sân ↑, tăng trưởng khán giả ↑ |
| **P5. Tài chính** *(ước tính)* | CLB có kiếm được tiền từ cầu thủ không? | (Tiền bán − tiền mua cầu thủ) 3 mùa / giá trị đội hình ↑, tiền bán cầu thủ / giá trị đội hình ↑ |
| **P6. Hiệu quả điều hành** | Ban lãnh đạo có làm tốt không? | Số lần thay HLV 3 mùa ↓, **thành tích vượt mức "đáng lẽ"** so với giá trị đội hình ↑ |
| **P7. An toàn (rủi ro)** | Có phụ thuộc vài ngôi sao không? | % giá trị nằm ở 3 cầu thủ đắt nhất ↓, độ biến động điểm/trận qua các mùa ↓ |

### Bước 3. Đổi chỉ số thành điểm 0–100
- Mỗi chỉ số được xếp hạng phần trăm trong cùng mùa. Ví dụ CLB có khán giả đông hơn 80% số CLB
  còn lại thì được 80 điểm ở chỉ số đó.
- **Điểm trụ cột** là trung bình các chỉ số của trụ cột đó.
- **Điểm FIPS** là trung bình có trọng số của 7 trụ cột. Mặc định các trụ cột có trọng số bằng nhau.

### Bước 4. Phân khúc giá
Nhà đầu tư thường không mua nổi Real Madrid, nên bảng xếp hạng còn chia CLB theo giá trị
đội hình (đại diện cho "giá mua"):
**A. Lớn** (>300 triệu €), **B. Trung** (100–300), **C. Nhỏ** (30–100), **D. Rất nhỏ** (<30).
Cột `hang_trong_phan_khuc` cho biết thứ hạng của CLB trong phân khúc của nó.

### Bước 5. Kiểm chứng ngược (backtest)
Mô hình chấm điểm từng mùa từ 2014 đến 2023, **chỉ dùng dữ liệu có đến cuối mùa đó**, rồi
xem giá trị đội hình của CLB thay đổi thế nào **2 mùa sau**. Nếu điểm cao đi kèm tăng giá trị
thì mô hình có ích.

Mô hình cũng thử thêm cách đặt **trọng số học từ dữ liệu** (`FIPS_hoc`): học trên các mùa
2014–2018, rồi kiểm tra trên 2019–2023, là những mùa mô hình chưa thấy khi học.

---

## 3. Kết quả

### Kiểm chứng ngược (giai đoạn kiểm tra 2019–2023)

| | Tương quan thứ hạng (Spearman) | Giá trị sau 2 mùa: nhóm 20% điểm cao | Nhóm 20% điểm thấp |
|---|---|---|---|
| **FIPS** (trọng số bằng nhau) | 0,31 | **+1%** | **−47%** |
| FIPS_hoc (trọng số học) | 0,31 | +4% | −46% |

Khi **bỏ các CLB đã xuống hạng**, tương quan chỉ còn 0,11. Nhóm điểm cao tăng +7%, nhóm điểm
thấp giảm −7%.

**Cách đọc:**
1. **Mô hình giỏi nhất ở việc *loại* CLB tồi.** Nhóm điểm thấp mất gần một nửa giá trị sau
   2 mùa, chủ yếu vì xuống hạng. Dùng FIPS làm bộ lọc đầu tiên giúp tránh được những khoản
   đầu tư thua lỗ nặng.
2. **Trong số CLB trụ hạng, khả năng *chọn ra* CLB tăng giá mạnh còn yếu.** Khoản chênh lệch
   khoảng 14 điểm phần trăm là có thật nhưng nhỏ. Các trụ cột Hiệu quả điều hành, Người hâm mộ
   và Tài chính dự báo tốt nhất ở nhóm này.
3. **Trọng số học từ dữ liệu không tốt hơn trọng số bằng nhau**, nên mô hình giữ trọng số bằng
   nhau vì đơn giản và dễ giải thích hơn.
4. **Trụ cột An toàn (P7) có tương quan âm với tăng giá trị.** CLB an toàn thường tăng giá
   chậm hơn, đúng với quy luật "rủi ro thấp thì lợi nhuận thấp". Nhà đầu tư thận trọng có thể
   tăng trọng số P7, nhà đầu tư mạo hiểm có thể giảm.

### Top CLB mùa 2025/26
Xem đầy đủ ở `outputs/fips_xep_hang_2025.csv`. Đứng đầu là **Benfica, Stuttgart, Lyon, Lille,
Sporting CP, Dortmund, Frankfurt**. Đây đều là những CLB thành tích tốt, có đá cúp châu Âu và
bán cầu thủ có lãi.

---

## 3b. Tầng 2: chấm sâu nhóm CLB lớn

**Tầng 1** chấm cả 204 CLB và dùng để **sàng lọc**, loại các CLB tồi.
**Tầng 2** chỉ chấm khoảng 30 CLB có doanh thu được Deloitte công bố, và dùng để **chọn trong
nhóm lớn**. Tầng 2 có 9 trụ cột: 7 trụ cột của Tầng 1, cộng thêm 2 trụ cột mới:

| Trụ cột mới | Chỉ số | Nguồn |
|---|---|---|
| **P8. Tài chính thật** | Doanh thu ↑, tăng trưởng doanh thu 3 mùa ↑ | Deloitte Money League |
| **P9. Định giá hấp dẫn** | Giá trị CLB / doanh thu ↓ (mua càng rẻ càng tốt), giá trị đội hình / giá trị CLB ↑ | Forbes, ECB (quy đổi USD sang EUR) |

**Chống nhìn trước tương lai:**
- Deloitte công bố doanh thu mùa s vào tháng 1 năm s+2, nên khi chấm mùa s, mô hình chỉ dùng doanh thu của mùa s-1.
- Forbes công bố danh sách năm Y vào khoảng tháng 4–5, nên danh sách đó được gán cho mùa Y-1.

**Ghép tên CLB:** xem [data/processed/ten_clb_ghep.csv](data/processed/ten_clb_ghep.csv).
Có 48 tên ghép tự động, 10 tên ghép tay (Inter, Roma, Lazio, Lyon, Marseille, Ajax…) và 11 tên bị
bỏ qua vì là CLB ngoài 12 giải (MLS, Brazil, Zenit).

### Kết quả kiểm chứng ngược Tầng 2 (2014–2023)

| Điểm | Tương quan với tăng giá trị đội hình | Tương quan với tăng **giá trị Forbes** |
|---|---|---|
| Tầng 1 (xếp hạng lại trong nhóm) | 0,08 | 0,14 |
| **Tầng 2** | 0,08 | **0,16** (p ≈ 0,06) |
| Riêng P9 Định giá | −0,01 | 0,12 |

**Cách đọc, nói thẳng:**
- **Tầng 2 chưa giúp dự báo tốt hơn rõ rệt.** Mức cải thiện với giá trị Forbes (0,14 lên 0,16) là
  nhỏ. Kiểm định hoán vị cho p ≈ 0,06, tức **chưa đạt mức ý nghĩa thống kê 5%**. Mẫu quá nhỏ:
  khoảng 14 CLB mỗi mùa có cả 2 năm số liệu Forbes, 8 mùa.
- **Giá trị chính của Tầng 2 là cho biết *giá mua*.** Ví dụ mùa 2025/26, Stuttgart và Aston
  Villa có giá trị CLB chỉ khoảng 3 lần doanh thu, trong khi Manchester United là 8,3 lần và Real
  Madrid là 7,5 lần.
- Muốn Tầng 2 mạnh hơn cần thêm dữ liệu lương, lợi nhuận, nợ (xem [KIEM_TRA_DU_LIEU.md](KIEM_TRA_DU_LIEU.md)).

### Top Tầng 2 mùa 2025/26
Xem đủ ở `outputs/fips_tang2_xep_hang_2025.csv`. Đứng đầu là **Stuttgart, Arsenal, Benfica,
Dortmund, Bayern, Aston Villa, Inter**. Cột `hang_T1_tren_204` cho biết thứ hạng của CLB đó trong
Tầng 1.

---

## 4. Đối chiếu với 8 khía cạnh cần phân tích

| Khía cạnh | Mức độ có trong mô hình | Ghi chú |
|---|---|---|
| Tài chính CLB | 🟡 **Ước tính** (P5) | Mới dùng dòng tiền chuyển nhượng. Còn thiếu doanh thu, lương/doanh thu, lợi nhuận, nợ, EV/Doanh thu |
| Thành tích và đội hình | 🟢 Đủ (P1, P2, P7) | Thời hạn hợp đồng chưa dùng vì dữ liệu chỉ có ảnh chụp hiện tại |
| Giải đấu | 🟢 Đủ (P3) | Chưa có số liệu chia tiền bản quyền thật của từng giải |
| Người hâm mộ | 🟡 Một phần (P4) | Có khán giả đến sân. Thiếu mạng xã hội, lượt xem, độ tuổi và quốc gia của fan |
| Thương hiệu và hình ảnh | 🔴 Chưa có | Cần dữ liệu nhà tài trợ, Brand Finance, sentiment báo chí |
| Ban điều hành | 🟡 Ước tính (P6) | Có số lần thay HLV và hiệu quả dùng tiền. Thiếu cơ cấu sở hữu, mức độ minh bạch |
| Rủi ro và quy định | 🟡 Một phần (P3, lớp Rủi ro) | Có rủi ro xuống hạng, phụ thuộc ngôi sao, tỷ giá. Thiếu án phạt FFP, luật sở hữu đa CLB |
| Khả năng thoái vốn | 🔴 Chưa có | Cần danh sách thương vụ mua bán CLB gần đây và mức định giá |

---

## 5. Tuỳ chỉnh

Mọi cài đặt nằm trong `model/config.py`:
- **Trọng số**: mặc định học từ dữ liệu (`WEIGHT_METHOD`, xem `scoring.data_weights`).
  Các chỉ số rủi ro (phụ thuộc ngôi sao, tỷ giá) nằm ở `RISK_LAYER`, xử lý ở lớp Rủi ro theo khẩu vị nhà đầu tư.
- **Thêm hoặc bớt giải đấu**: sửa `LEAGUES`.
- **Thêm chỉ số**: tính chỉ số trong `model/features.py`, rồi khai báo trong `PILLARS`.

Sửa xong thì chạy lại `python model/run_model.py`.

---

## 6. Hạn chế (cần nêu trong báo cáo)
- **Giá trị Transfermarkt là ước tính của cộng đồng**, không phải giá giao dịch thật.
- **Giá trị đội hình không phải giá trị doanh nghiệp.** Mô hình đo tài sản cầu thủ, chưa đo
  sân vận động, thương hiệu hay nợ.
- **CLB xuống hạng bị tụt giá trị "giả" một phần**: Transfermarkt không theo dõi đầy đủ cầu
  thủ ở giải hạng dưới. Vì vậy mới có thêm phần kiểm chứng "bỏ CLB xuống hạng".
- Sức chứa sân lấy theo số liệu hiện tại, áp cho mọi mùa.
- Mùa 2020/21 không có khán giả vì COVID nên được bỏ khỏi các chỉ số người hâm mộ.

## Dữ liệu bổ sung đã tải
Báo cáo Deloitte, UEFA, Brand Finance, Premier League, tỷ giá ECB và các bảng Wikipedia đã
được tải về `data/raw/nguon_goc/` (file gốc) và trích ra `data/raw/trich_xuat/` (CSV). Tầng 2 đã
dùng doanh thu Deloitte, định giá Forbes và tỷ giá. Các dữ liệu còn lại (chủ sở hữu, hệ số UEFA,
tiền bản quyền PL, appearances) **chưa dùng**. Xem [data/raw/nguon_goc/README.md](data/raw/nguon_goc/README.md).

## 7. Bước tiếp theo
1. Nhập tay dữ liệu tài chính thật cho khoảng 30 CLB lớn vào `data/raw/manual/finance_manual.csv`
   (nguồn: Deloitte Money League, báo cáo thường niên CLB), rồi thêm vào P5.
2. Bổ sung dữ liệu thương hiệu, mạng xã hội, sở hữu và thương vụ mua bán CLB (xem
   `MISSING_ASPECTS` trong `config.py`).
3. Dùng Machine Learning (Random Forest, XGBoost) dự báo tăng giá trị, so sánh với FIPS.
4. Làm dashboard để chọn CLB và xem biểu đồ radar 7 trụ cột.

## Cấu trúc thư mục
```
FOOTBALL ANALYTIC MODELS/
├── data/
│   ├── raw/              # dữ liệu gốc, không sửa
│   └── processed/        # bảng CLB x mùa đã xử lý
├── model/
│   ├── config.py         # cài đặt: giải, mùa, trụ cột, trọng số
│   ├── features.py       # tính chỉ số từ dữ liệu thô
│   ├── scoring.py        # chấm điểm 0-100 và kiểm chứng ngược
│   ├── finance.py        # Tầng 2: ghép doanh thu Deloitte, định giá Forbes
│   ├── tier2.py          # Tầng 2: trụ cột tài chính, định giá, chấm điểm
│   ├── horizon.py        # mô hình theo kỳ hạn đầu tư (học trọng số cho từng số năm)
│   └── run_model.py      # chạy toàn bộ
├── outputs/              # bảng xếp hạng và kết quả kiểm chứng
├── goi_y_dau_tu.py       # ⭐ nhập số năm -> gợi ý CLB
└── requirements.txt
```
