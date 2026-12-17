"""Bước 2.2: HỆ SỐ ELO cho mọi CLB (sức mạnh thật, cập nhật sau từng trận).

Ý tưởng Elo (như xếp hạng cờ vua): mỗi đội có 1 con số sức mạnh.
  * Trước trận: từ chênh lệch Elo -> xác suất thắng kỳ vọng.
  * Sau trận: thắng đội mạnh hơn được cộng nhiều điểm, thua đội yếu hơn bị trừ nhiều điểm.
Khác bảng xếp hạng: Elo tính cả sức mạnh đối thủ và nối được các giải với nhau qua cúp châu Âu
(thắng một đội Anh ở Champions League được cộng nhiều hơn thắng một đội Đan Mạch).

Thông số (theo cách làm phổ biến của World Football Elo / ClubElo):
  K = 20, lợi thế sân nhà = 65 điểm, nhân thêm theo cách biệt bàn thắng.
  Điểm khởi đầu: 1500 + 150 x (giá trị đội hình đã chuẩn hoá) khi CLB xuất hiện lần đầu,
  nên mùa đầu (2012/13) không phải bắt đầu "mọi đội ngang nhau". Đội không có giá trị đội hình
  (đối thủ nhỏ ở vòng loại cúp châu Âu): 1350.
Trận dùng: giải VĐQG (mọi giải có trong dữ liệu) + Champions League, Europa League, Conference League
và vòng loại. Không dùng cúp quốc gia (đội hình thường xoay vòng).

Chạy thử: python model/elo.py   -> in kiểm tra độ chính xác và lưu data/processed/elo_theo_mua.csv
"""
import numpy as np
import pandas as pd

from config import FIRST_SEASON, PROCESSED, RAW, SCORE_SEASON

K = 20
HOME_ADV = 65
BASE, SPREAD, UNKNOWN = 1500, 150, 1350
CUPS = {"CL", "CLQ", "EL", "ELQ", "UCOL", "ECLQ"}


def _g(gd: int) -> float:
    """Hệ số theo cách biệt: thắng đậm được cộng nhiều hơn (World Football Elo)."""
    gd = abs(gd)
    return 1.0 if gd <= 1 else 1.5 if gd == 2 else (11 + gd) / 8


def load_games() -> pd.DataFrame:
    g = pd.read_csv(RAW / "games.csv",
                    usecols=["game_id", "competition_id", "competition_type", "season", "date",
                             "home_club_id", "away_club_id", "home_club_goals", "away_club_goals"],
                    parse_dates=["date"])
    g = g[((g.competition_type == "domestic_league") | g.competition_id.isin(CUPS))
          & g.season.between(FIRST_SEASON, SCORE_SEASON)]
    return g.sort_values(["date", "game_id"]).reset_index(drop=True)


def initial_ratings(sv: pd.DataFrame) -> dict:
    """Điểm khởi đầu theo giá trị đội hình ở lần đầu CLB có định giá."""
    first = sv.dropna(subset=["squad_value"]).sort_values("season").drop_duplicates("club_id")
    z = np.log(first.squad_value)
    z = (z - z.mean()) / z.std()
    return dict(zip(first.club_id, BASE + SPREAD * z))


def run_elo(games: pd.DataFrame, init: dict):
    """Chạy Elo qua từng trận. Trả về bảng trận (kèm xác suất dự báo trước trận) và Elo sau mỗi trận."""
    r = {}
    pre_h, pre_a, exp_h = np.empty(len(games)), np.empty(len(games)), np.empty(len(games))
    hist = []
    for i, (d, h, a, hg, ag) in enumerate(games[["date", "home_club_id", "away_club_id",
                                                  "home_club_goals", "away_club_goals"]].itertuples(index=False)):
        rh, ra = r.get(h, init.get(h, UNKNOWN)), r.get(a, init.get(a, UNKNOWN))
        e = 1 / (1 + 10 ** (-(rh + HOME_ADV - ra) / 400))
        s = 1.0 if hg > ag else 0.5 if hg == ag else 0.0
        delta = K * _g(hg - ag) * (s - e)
        r[h], r[a] = rh + delta, ra - delta
        pre_h[i], pre_a[i], exp_h[i] = rh, ra, e
        hist.append((d, h, r[h]))
        hist.append((d, a, r[a]))
    games = games.assign(elo_home_pre=pre_h, elo_away_pre=pre_a, p_home_expected=exp_h)
    return games, pd.DataFrame(hist, columns=["date", "club_id", "elo"])


def season_elo(hist: pd.DataFrame, cutoff) -> pd.DataFrame:
    """Elo của mọi CLB tại ngày chốt mỗi mùa (trận cuối cùng trước ngày chốt)."""
    rows = []
    for s in range(FIRST_SEASON, SCORE_SEASON + 1):
        h = hist[hist.date <= cutoff(s)].drop_duplicates("club_id", keep="last")
        rows.append(h.assign(season=s)[["club_id", "season", "elo"]])
    e = pd.concat(rows, ignore_index=True)
    prev = e.assign(season=e.season + 1).rename(columns={"elo": "_elo_prev"})
    e = e.merge(prev, on=["club_id", "season"], how="left")
    e["elo_change_1y"] = e.elo - e._elo_prev
    return e.drop(columns="_elo_prev")


def build_elo(sv: pd.DataFrame, cutoff) -> tuple[pd.DataFrame, pd.DataFrame]:
    games, hist = run_elo(load_games(), initial_ratings(sv))
    e = season_elo(hist, cutoff)
    e.to_csv(PROCESSED / "elo_theo_mua.csv", index=False, encoding="utf-8-sig")
    return e, games


if __name__ == "__main__":
    from features import _cutoff, build_panel
    from sklearn.metrics import log_loss

    panel, sv = build_panel()
    e, games = build_elo(sv, _cutoff)
    games = games[games.season >= FIRST_SEASON + 1]          # bỏ mùa đầu (Elo còn đang "làm nóng")
    res = np.select([games.home_club_goals > games.away_club_goals,
                     games.home_club_goals == games.away_club_goals], [2, 1], 0)
    # Dự báo 3 kết quả từ Elo: tách xác suất hoà theo tỷ lệ hoà thực tế (~26%)
    p_draw = (res == 1).mean()
    ph = games.p_home_expected * (1 - p_draw) + 0 * p_draw
    p = np.c_[(1 - games.p_home_expected) * (1 - p_draw), np.full(len(games), p_draw), ph]
    p = p / p.sum(axis=1, keepdims=True)
    base = np.bincount(res, minlength=3) / len(res)
    print(f"\nKIỂM TRA ELO trên {len(games):,} trận (2013/14 trở đi)")
    print(f"  Đoán đúng đội thắng (bỏ trận hoà): "
          f"{((games.p_home_expected > 0.5) == (games.home_club_goals > games.away_club_goals))[res != 1].mean():.1%}")
    print(f"  Log-loss Elo: {log_loss(res, p):.3f}  |  đoán theo tỷ lệ chung (không biết gì): "
          f"{log_loss(res, np.tile(base, (len(res), 1))):.3f}   (càng thấp càng tốt)")
    top = e[e.season == SCORE_SEASON].merge(panel[["club_id", "club_name"]].drop_duplicates(), on="club_id")
    print("\n  Top 10 Elo tại ngày chốt mùa 2025/26:")
    print(top.nlargest(10, "elo")[["club_name", "elo", "elo_change_1y"]].round(0).to_string(index=False))
