# Lượt xem Wikipedia của CLB

Tải ngày 18/12/2026 bằng `scripts/tai_wikipedia_luot_xem.py`.

- Trang của CLB: Wikidata, ghép bằng mã Transfermarkt (P7223); 4 CLB thiếu mã được ghép tay (xem cột cach_ghep): https://query.wikidata.org/
- Lượt xem: Wikimedia Pageviews API, theo tháng, chỉ người dùng thật (agent=user):
  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{ngôn ngữ}.wikipedia/all-access/user/{trang}/monthly/...`
- Khoảng thời gian: 07/2015 – 11/2026. Ngôn ngữ: en, vi, es, it, de, fr, nl, pt, tr, el, da.
- Giới hạn: chỉ đếm lượt xem vào tên trang HIỆN TẠI; nếu trang từng đổi tên, lượt xem dưới tên cũ không được tính.
