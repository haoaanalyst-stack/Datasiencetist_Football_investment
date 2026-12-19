# FIPS – Mô hình chấm điểm tiềm năng đầu tư CLB bóng đá châu Âu

**Câu hỏi:** Nếu muốn mua cổ phần một CLB bóng đá, nên chọn CLB nào?

**Cách trả lời:** chấm điểm mỗi CLB từ 0 đến 100 (điểm **FIPS**) dựa trên 6 trụ cột, rồi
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
trọng (hồi quy phân vị trên điểm 6 trụ cột). Ví dụ:
- Kỳ hạn **1 năm**: Thành tích và Tài sản đội hình quan trọng nhất.
- Kỳ hạn **3 năm**: Tài sản đội hình và Người hâm mộ quan trọng nhất.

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

Chạy mất khoảng 15 giây và tạo ra các file sau:

| File | Nội dung |
|---|---|
| `outputs/fips_xep_hang_2025.csv` | **Bảng xếp hạng chính**: 204 CLB mùa 2025/26, điểm tổng, điểm 6 trụ cột, phân khúc giá |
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
| **P1. Thành tích** | Đội có mạnh và đang lên không? | **Hệ số Elo** ↑, thay đổi Elo 1 năm ↑, vị trí trên bảng xếp hạng ↑, số trận cúp châu Âu 3 mùa ↑, xu hướng điểm/trận ↑ |
| **P2. Tài sản đội hình** | Cầu thủ có phải tài sản đang tăng giá không? | Giá trị đội hình ↑, tăng trưởng giá trị 2 mùa ↑, % giá trị và % số phút của cầu thủ ≤ 23 tuổi ↑, tuổi trung bình ↓ |
| **P3. Sức mạnh giải đấu** | Giải có đảm bảo thu nhập không? | Giá trị đội hình trung bình của giải ↑ (đại diện cho tiền bản quyền), số mùa nằm nhóm 3 đội cuối hoặc ở giải dưới ↓ |
| **P4. Người hâm mộ** | Fan có đông và đang tăng không? | Khán giả trung bình sân nhà ↑, % lấp đầy sân ↑, tăng trưởng khán giả ↑ |
| **P5. Tài chính** *(ước tính)* | CLB có kiếm được tiền từ cầu thủ không? | Tiền bán cầu thủ 3 mùa / giá trị đội hình ↑ |
| **P6. Hiệu quả điều hành** | Ban lãnh đạo có làm tốt không? | Số lần thay HLV 3 mùa ↓, **thành tích vượt mức "đáng lẽ"** so với giá trị đội hình ↑, % số phút của cầu thủ cũ ↑ |

**Chỉ số không cộng vào điểm** mà để dành cho các lớp sau:
- **Lớp Rủi ro** (`RISK_LAYER`): phụ thuộc ngôi sao, mất giá và biến động tỷ giá.
- **Lớp Định giá** (`VALUATION_LAYER`): thương hiệu, đo bằng lượt xem Wikipedia tiếng Anh và tiếng Việt. Đã thử
  đưa vào điểm nhưng không giúp dự báo tốt hơn, vì trùng nhiều với Người hâm mộ và Giải đấu.

Mỗi chỉ số được giữ hay bỏ dựa trên giai đoạn học 2013–2018, xem `outputs/sang_loc_chi_so.csv`.

### Bước 3. Đổi chỉ số thành điểm 0–100
- Mỗi chỉ số được xếp hạng phần trăm trong cùng mùa. Ví dụ CLB có khán giả đông hơn 80% số CLB
  còn lại thì được 80 điểm ở chỉ số đó.
- **Điểm trụ cột** là trung bình các chỉ số của trụ cột đó.
- **Điểm FIPS** là trung bình của 6 trụ cột, trọng số bằng nhau.

### Bước 4. Phân khúc giá
Nhà đầu tư thường không mua nổi Real Madrid, nên bảng xếp hạng còn chia CLB theo giá trị
đội hình (đại diện cho "giá mua"):
**A. Lớn** (>300 triệu €), **B. Trung** (100–300), **C. Nhỏ** (30–100), **D. Rất nhỏ** (<30).
Cột `hang_trong_phan_khuc` cho biết thứ hạng của CLB trong phân khúc của nó.

### Bước 5. Kiểm chứng ngược (backtest)
Mô hình chấm điểm từng mùa từ 2014 đến 2023, **chỉ dùng dữ liệu có đến cuối mùa đó**, rồi
xem giá trị đội hình của CLB thay đổi thế nào **2 mùa sau**. Nếu điểm cao đi kèm tăng giá trị
thì mô hình có ích.

Mô hình cũng thử 4 cách đặt trọng số: bằng nhau, Entropy, học từ dữ liệu, theo kỳ hạn (`model/trong_so.py`).
Mỗi mùa chỉ được học từ những mùa đã biết kết quả lúc đó.

---

## 3. Kết quả

### Kiểm chứng ngược (giai đoạn kiểm tra 2019–2023)

| | Tương quan thứ hạng (Spearman) | Giá trị sau 2 mùa: nhóm 20% điểm cao | Nhóm 20% điểm thấp |
|---|---|---|---|
| **FIPS** (trọng số bằng nhau) | 0,29 | **+3%** | **−40%** |
| FIPS_hoc (trọng số học) | 0,29 | +4% | −39% |

Khi **bỏ các CLB đã xuống hạng**, tương quan chỉ còn 0,09. Nhóm điểm cao tăng +4%, nhóm điểm
thấp giảm −2%.

**Cách đọc:**
1. **Mô hình giỏi nhất ở việc *loại* CLB tồi.** Nhóm điểm thấp mất khoảng 40% giá trị sau
   2 mùa, chủ yếu vì xuống hạng. Dùng FIPS làm bộ lọc đầu tiên giúp tránh được những khoản
   đầu tư thua lỗ nặng.
2. **Trong số CLB trụ hạng, khả năng *chọn ra* CLB tăng giá mạnh còn rất yếu.** Khoản chênh lệch
   chỉ khoảng 6 điểm phần trăm.
3. **Trọng số học từ dữ liệu không tốt hơn trọng số bằng nhau**, và cho ra cùng 10 CLB trong top 10,
   nên mô hình dùng trọng số bằng nhau vì đơn giản và dễ giải thích hơn.
4. **Bộ chỉ số mới không dự báo tốt hơn bộ ban đầu** ở giai đoạn kiểm tra (cùng khoảng 0,29), dù tốt hơn ở
   giai đoạn học (0,52 so với 0,50). Xem `outputs/so_sanh_ban_diem.csv`.

### Top CLB mùa 2025/26
Xem đầy đủ ở `outputs/fips_xep_hang_2025.csv`. Đứng đầu là **Stuttgart, RB Leipzig, Frankfurt, Dortmund,
Club Brugge, Lens, Brighton, Bournemouth, Porto, Bayern**. Khi đổi trọng số ngẫu nhiên ±20%, trung bình
9,2/10 CLB vẫn ở lại top 10; Porto và Bayern nằm gần ranh giới (`outputs/do_nhay_top10.csv`).

---

## 3b. Tầng 2: chấm sâu nhóm CLB lớn

**Tầng 1** chấm cả 204 CLB và dùng để **sàng lọc**, loại các CLB tồi.
**Tầng 2** chỉ chấm khoảng 30 CLB có doanh thu được Deloitte công bố, và dùng để **chọn trong
nhóm lớn**. Tầng 2 có 8 trụ cột: 6 trụ cột của Tầng 1, cộng thêm 2 trụ cột mới (tên P8, P9):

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
| Tầng 1 (xếp hạng lại trong nhóm) | 0,16 | 0,23 |
| **Tầng 2** | 0,12 | 0,23 |
| Riêng P9 Định giá | −0,04 | 0,14 |

**Cách đọc, nói thẳng:**
- **Tầng 2 không giúp dự báo tốt hơn Tầng 1**: ngang nhau với giá trị Forbes (0,23), kém hơn một chút với giá
  trị đội hình. Mẫu lại nhỏ: khoảng 14 CLB mỗi mùa có cả 2 năm số liệu Forbes, 8 mùa.
- **Giá trị chính của Tầng 2 là cho biết *giá mua*.** Ví dụ mùa 2025/26, Stuttgart và Aston
  Villa có giá trị CLB chỉ khoảng 3 lần doanh thu, trong khi Manchester United là 8,3 lần và Real
  Madrid là 7,5 lần.
- Muốn Tầng 2 mạnh hơn cần thêm dữ liệu lương, lợi nhuận, nợ (xem [KIEM_TRA_DU_LIEU.md](KIEM_TRA_DU_LIEU.md)).

### Top Tầng 2 mùa 2025/26
Xem đủ ở `outputs/fips_tang2_xep_hang_2025.csv`. Đứng đầu là **Stuttgart, Aston Villa, Dortmund,
Bayern, Brighton, Arsenal, Inter**. Cột `hang_T1_tren_204` cho biết thứ hạng của CLB đó trong
Tầng 1.

---

## 4. Đối chiếu với 8 khía cạnh cần phân tích

| Khía cạnh | Mức độ có trong mô hình | Ghi chú |
|---|---|---|
| Tài chính CLB | 🟡 **Ước tính** (P5) | Mới dùng dòng tiền chuyển nhượng. Còn thiếu doanh thu, lương/doanh thu, lợi nhuận, nợ, EV/Doanh thu |
| Thành tích và đội hình | 🟢 Đủ (P1, P2) | Thời hạn hợp đồng chưa dùng vì dữ liệu chỉ có ảnh chụp hiện tại |
| Giải đấu | 🟢 Đủ (P3) | Chưa có số liệu chia tiền bản quyền thật của từng giải |
| Người hâm mộ | 🟡 Một phần (P4) | Có khán giả đến sân. Thiếu mạng xã hội, độ tuổi và quốc gia của fan |
| Thương hiệu và hình ảnh | 🟡 Một phần (lớp Định giá) | Có lượt xem Wikipedia. Thiếu nhà tài trợ, Brand Finance, sentiment báo chí |
| Ban điều hành | 🟡 Ước tính (P6) | Có số lần thay HLV và hiệu quả dùng tiền. Thiếu cơ cấu sở hữu, mức độ minh bạch |
| Rủi ro và quy định | 🟡 Một phần (P3, lớp Rủi ro) | Có rủi ro xuống hạng, phụ thuộc ngôi sao, tỷ giá. Thiếu án phạt FFP, luật sở hữu đa CLB |
| Khả năng thoái vốn | 🔴 Chưa có | Cần danh sách thương vụ mua bán CLB gần đây và mức định giá |

---

## 5. Tuỳ chỉnh

Mọi cài đặt nằm trong `model/config.py`:
- **Trọng số**: mặc định bằng nhau. Đổi `WEIGHT_METHOD` thành `hoc_tu_du_lieu` để học từ dữ liệu.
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
- % lấp đầy sân = khán giả trung bình / trận đông nhất mùa, vì không có sức chứa sân theo từng mùa.
- Mùa 2020/21 (không khán giả) và 2021/22 (mỗi nước hạn chế một mức) được bỏ khỏi các chỉ số người hâm mộ.
- Lượt xem Wikipedia tiếng Việt: nhiều trang được tạo muộn, nên số 0 chưa chắc là không ai quan tâm.

## Dữ liệu bổ sung đã tải
Báo cáo Deloitte, UEFA, Brand Finance, Premier League, tỷ giá ECB và các bảng Wikipedia đã
được tải về `data/raw/nguon_goc/` (file gốc) và trích ra `data/raw/trich_xuat/` (CSV). Tầng 2 đã
dùng doanh thu Deloitte, định giá Forbes và tỷ giá. Các dữ liệu còn lại (chủ sở hữu, hệ số UEFA,
tiền bản quyền PL) **chưa dùng**. Xem [data/raw/nguon_goc/README.md](data/raw/nguon_goc/README.md).

## 7. Bước tiếp theo
1. Nhập tay dữ liệu tài chính thật cho khoảng 30 CLB lớn vào `data/raw/manual/finance_manual.csv`
   (nguồn: Deloitte Money League, báo cáo thường niên CLB), rồi thêm vào P5.
2. Bổ sung dữ liệu thương hiệu, mạng xã hội, sở hữu và thương vụ mua bán CLB (xem
   `MISSING_ASPECTS` trong `config.py`).
3. Dùng Machine Learning (Random Forest, XGBoost) dự báo tăng giá trị, so sánh với FIPS.
4. Làm dashboard để chọn CLB và xem biểu đồ radar 6 trụ cột.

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
