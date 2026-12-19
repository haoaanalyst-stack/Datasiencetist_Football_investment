# Lượt xem Wikipedia của CLB

Tải ngày 18/12/2026 bằng `scripts/tai_wikipedia_luot_xem.py`.

- Trang của CLB: Wikidata, ghép bằng mã Transfermarkt (P7223); 4 CLB thiếu mã được ghép tay (xem cột cach_ghep): https://query.wikidata.org/
- Lượt xem: Wikimedia Pageviews API, theo tháng, chỉ người dùng thật (agent=user):
  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{ngôn ngữ}.wikipedia/all-access/user/{trang}/monthly/...`
- Khoảng thời gian: 07/2015 – 11/2026. Ngôn ngữ: en, vi, es, it, de, fr, nl, pt, tr, el, da.
- Giới hạn: chỉ đếm lượt xem vào tên trang HIỆN TẠI; nếu trang từng đổi tên, lượt xem dưới tên cũ không được tính.
- Bù lượt xem dưới tên cũ (19/12/2026, `scripts/tai_wikipedia_ten_cu.py`): `ten_cu_cua_trang.csv`, `luot_xem_ten_cu.csv`; `ra_soat_buoc_nhay.csv` ghi các bước nhảy đã rà bằng lịch sử trang.
- Tiếng Việt: nhiều trang được tạo muộn, trước đó lượt xem = 0 dù CLB vẫn có thể có người hâm mộ ở Việt Nam.
