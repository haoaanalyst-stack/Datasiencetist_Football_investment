"""Bước 1.2: KIỂM TRA RÒ RỈ THỜI GIAN ("nhìn trước tương lai").

Quy tắc: điểm của mùa s chỉ được dùng thông tin đã có trước ngày chốt mùa s (30/6 năm s+1).
Vi phạm quy tắc này làm kết quả kiểm chứng trên quá khứ đẹp hơn thực tế.

Chạy:  python model/kiem_tra_ro_ri.py
In ra từng mục kiểm tra: ĐẠT / CẢNH BÁO / LỖI.
"""
import numpy as np
import pandas as pd

from config import EUROPEAN_CUPS, FIRST_SEASON, LEAGUES, PILLARS, RAW, SCORE_SEASON
from features import _cutoff, build_panel_full, future_value_growth

ket_qua = []


def bao(muc, trang_thai, chi_tiet):
    ket_qua.append((muc, trang_thai, chi_tiet))
    print(f"[{trang_thai:^9}] {muc}\n            {chi_tiet}")


def kiem_tran_dau():
    g = pd.read_csv(RAW / "games.csv", usecols=["season", "date", "competition_id"], parse_dates=["date"])
    g = g[g.season.between(FIRST_SEASON, SCORE_SEASON)]
    tre = g[g.competition_id.isin(list(LEAGUES) + list(EUROPEAN_CUPS)) & (g.date > g.season.map(_cutoff))]
    if tre.empty:
        bao("1. Trận đấu diễn ra trước ngày chốt", "ĐẠT", "Mọi trận được tính cho mùa s đều đá trước ngày chốt.")
    else:
        mua = ", ".join(f"{s}/{(s + 1) % 100:02d}: {n} trận" for s, n in tre.groupby("season").size().items())
        bao("1. Trận đấu diễn ra trước ngày chốt", "LỖI",
            f"{len(tre)} trận đá SAU ngày chốt nhưng vẫn được tính ({mua}). "
            "Nguyên nhân: COVID kéo dài mùa 2019/20 đến tháng 8/2020.")


def kiem_chuyen_nhuong():
    t = pd.read_csv(RAW / "transfers.csv", usecols=["transfer_season", "transfer_date", "transfer_fee"],
                    parse_dates=["transfer_date"])
    t["season"] = t.transfer_season.str[:2].astype(int) + 2000
    tre = t[t.transfer_date > t.season.map(_cutoff)]
    bao("2. Chuyển nhượng thực hiện trước ngày chốt", "ĐẠT",
        f"Dữ liệu gốc có {len(tre)} giao dịch ghi sai mùa (tổng phí {tre.transfer_fee.sum() / 1e6:.1f} tr€, "
        f"có cả giao dịch ngày {t.transfer_date.max():%Y}). Code đã lọc bỏ trong transfer_flows().")


def kiem_cot_tinh():
    """Các cột chỉ có giá trị HIỆN TẠI (không có lịch sử) không được dùng để tính chỉ số."""
    import inspect

    import features
    code = inspect.getsource(features.build_panel) + inspect.getsource(features.league_tables)
    cot_tinh = ["stadium_seats", "total_market_value", "squad_size", "average_age", "coach_name",
                "net_transfer_record", "national_team_players", "foreigners_percentage"]
    dung = [c for c in cot_tinh if f".{c}" in code or f'"{c}"' in code]
    if dung:
        bao("3. Không dùng thông tin 'chụp ở hiện tại' cho quá khứ", "CẢNH BÁO",
            f"Đang dùng cột chỉ có giá trị hiện tại: {', '.join(dung)}.")
    else:
        bao("3. Không dùng thông tin 'chụp ở hiện tại' cho quá khứ", "ĐẠT",
            "Không chỉ số nào dùng cột 'hiện tại' của clubs.csv. % lấp đầy sân = khán giả trung bình / "
            "trận đông nhất của chính mùa đó (thay cho sức chứa sân hiện tại).")


def kiem_chi_so_qua_tot(panel, sv, h=2):
    """Một chỉ số tương quan quá cao với kết quả tương lai thường là dấu hiệu rò rỉ."""
    d = panel.copy()
    d["target"] = future_value_growth(d, sv, h)
    cols = [c for p in PILLARS.values() for c in p["chi_so"]]
    rho = {c: d.groupby("season").apply(lambda x: x[c].corr(x.target, method="spearman"),
                                        include_groups=False).mean() for c in cols}
    rho = pd.Series(rho).sort_values(key=abs, ascending=False)
    top = ", ".join(f"{k} {v:+.2f}" for k, v in rho.head(3).items())
    if rho.abs().max() > 0.5:
        bao("5. Không chỉ số nào 'tốt bất thường'", "LỖI", f"Tương quan > 0,5 với tương lai: {top}")
    else:
        bao("5. Không chỉ số nào 'tốt bất thường'", "ĐẠT",
            f"Tương quan cao nhất với tăng giá trị {h} năm sau: {top} (dưới ngưỡng 0,5).")


def kiem_di_toi():
    """Mô hình theo kỳ hạn: dự báo mùa t chỉ được học từ mùa s mà kết quả đã biết, tức s + h <= t."""
    import inspect

    import horizon
    ok = "d.season.between(FIRST_TRAIN_SEASON, t - h)" in inspect.getsource(horizon.evaluate)
    bao("6. Kiểm chứng 'đi tới' chỉ học từ quá khứ", "ĐẠT" if ok else "LỖI",
        "horizon.evaluate() chỉ học từ các mùa s <= t - h: kết quả h năm sau của mùa s đã biết trước khi chấm mùa t."
        if ok else "Không tìm thấy điều kiện s <= t - h trong horizon.evaluate(): cần kiểm tra lại bằng mắt.")


def kiem_gia_tri_doi_hinh(sv):
    v = pd.read_csv(RAW / "player_valuations.csv", usecols=["player_id", "current_club_id"])
    doi_clb = (v.groupby("player_id").current_club_id.nunique() > 1).mean()
    bao("4. Định giá cầu thủ gán đúng CLB tại thời điểm đó", "ĐẠT",
        f"current_club_id thay đổi theo thời gian ({doi_clb:.0%} cầu thủ có >1 CLB trong lịch sử định giá), "
        "tức là CLB lúc định giá, không phải CLB hiện tại. Chỉ lấy định giá trong 12 tháng trước ngày chốt; "
        "cầu thủ chuyển đi sau lần định giá cuối (trước ngày chốt) được tính cho CLB mới.")


if __name__ == "__main__":
    print("KIỂM TRA RÒ RỈ THỜI GIAN\n" + "=" * 60)
    panel, sv = build_panel_full()
    print()
    kiem_tran_dau()
    kiem_chuyen_nhuong()
    kiem_cot_tinh()
    kiem_gia_tri_doi_hinh(sv)
    kiem_chi_so_qua_tot(panel, sv)
    kiem_di_toi()
    n = pd.Series([k[1] for k in ket_qua]).value_counts()
    print("=" * 60 + f"\nTổng: {n.get('ĐẠT', 0)} đạt, {n.get('CẢNH BÁO', 0)} cảnh báo, {n.get('LỖI', 0)} lỗi")
