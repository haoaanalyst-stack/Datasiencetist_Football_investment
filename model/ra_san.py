"""Bước 2.3: chỉ số từ DỮ LIỆU RA SÂN (ai đá bao nhiêu phút, ghi bao nhiêu bàn).

Nguồn: data/raw/transfermarkt/appearances.csv (1,9 triệu lượt ra sân, 2012-2026). Chỉ tính các
trận giải VĐQG của mùa s, tức là đã diễn ra trước ngày chốt (không nhìn trước).

Chỉ số (hướng ghi là GIẢ THUYẾT, bước 2.5 sẽ kiểm tra bằng dữ liệu):
  top_scorer_goal_share  % bàn thắng của đội do 1 cầu thủ ghi           ↓  (mất người này là mất bàn thắng)
  u23_minutes_share      % số phút do cầu thủ <= 23 tuổi đá               ↑  (cầu thủ trẻ được ra sân -> tăng giá)
  minutes_continuity     % số phút do cầu thủ đã đá cho CLB mùa trước    ↑  (đội hình ổn định)
"""
import numpy as np
import pandas as pd

from config import FIRST_SEASON, LEAGUES, RAW, SCORE_SEASON


def appearance_features() -> pd.DataFrame:
    a = pd.read_csv(RAW / "appearances.csv",
                    usecols=["game_id", "player_id", "player_club_id", "date", "competition_id",
                             "goals", "minutes_played"],
                    parse_dates=["date"])
    a = a[a.competition_id.isin(LEAGUES)]
    season = pd.read_csv(RAW / "games.csv", usecols=["game_id", "season"]).set_index("game_id").season
    a["season"] = a.game_id.map(season)
    a = a[a.season.between(FIRST_SEASON, SCORE_SEASON)]
    dob = pd.read_csv(RAW / "players.csv", usecols=["player_id", "date_of_birth"],
                      parse_dates=["date_of_birth"]).set_index("player_id").date_of_birth
    a["age"] = (a.date - a.player_id.map(dob)).dt.days / 365.25
    a = a.rename(columns={"player_club_id": "club_id"})

    per = (a.groupby(["club_id", "season", "player_id"])
             .agg(minutes=("minutes_played", "sum"), goals=("goals", "sum"), age=("age", "median"))
             .reset_index())
    g = per.groupby(["club_id", "season"])
    out = pd.DataFrame({
        "team_minutes": g.minutes.sum(),
        "team_goals": g.goals.sum(),
        "top_goals": g.goals.max(),
        "u23_minutes": per.assign(m=per.minutes.where(per.age <= 23, 0)).groupby(["club_id", "season"]).m.sum(),
    }).reset_index()
    out["top_scorer_goal_share"] = out.top_goals / out.team_goals.where(out.team_goals > 0)
    out["u23_minutes_share"] = out.u23_minutes / out.team_minutes

    # Ổn định: số phút mùa s của những cầu thủ đã ra sân cho CLB này ở mùa s-1
    prev = per[["club_id", "season", "player_id"]].assign(season=per.season + 1, da_o_mua_truoc=1)
    cont = per.merge(prev, on=["club_id", "season", "player_id"], how="left")
    cont = cont.assign(m=cont.minutes.where(cont.da_o_mua_truoc == 1, 0)).groupby(["club_id", "season"]).m.sum()
    out = out.merge(cont.rename("cont_minutes").reset_index(), on=["club_id", "season"], how="left")
    out["minutes_continuity"] = out.cont_minutes / out.team_minutes
    # Chưa có dữ liệu mùa trước (mùa đầu, hoặc CLB vừa lên hạng: mùa trước đá giải dưới, không có trong dữ liệu)
    # -> để trống, KHÔNG phải 0
    co_mua_truoc = set(zip(per.club_id, per.season + 1))
    out.loc[[(c, s) not in co_mua_truoc for c, s in zip(out.club_id, out.season)], "minutes_continuity"] = np.nan
    # Độ phủ: một số CLB-mùa thiếu đội hình ra sân (vd. Atlético 2014/15 chỉ có vài trận).
    # Số phút ghi nhận < 80% số phút thực (số trận x 90 phút x 11 người) -> cả 3 chỉ số để trống.
    gm = pd.read_csv(RAW / "games.csv", usecols=["competition_id", "season", "home_club_id", "away_club_id"])
    gm = gm[gm.competition_id.isin(LEAGUES)]
    n = pd.concat([gm.rename(columns={"home_club_id": "club_id"}), gm.rename(columns={"away_club_id": "club_id"})])
    n = n.groupby(["club_id", "season"]).size().rename("n_games").reset_index()
    out = out.merge(n, on=["club_id", "season"], how="left")
    out["do_phu"] = out.team_minutes / (out.n_games * 90 * 11)
    thieu = out.do_phu < 0.8
    cols = ["top_scorer_goal_share", "u23_minutes_share", "minutes_continuity"]
    out.loc[thieu, cols] = np.nan
    # mùa trước thiếu dữ liệu thì độ ổn định cũng không tin được
    thieu_truoc = set(zip(out.club_id[thieu], out.season[thieu] + 1))
    out.loc[[(c, s) in thieu_truoc for c, s in zip(out.club_id, out.season)], "minutes_continuity"] = np.nan
    return out[["club_id", "season", "do_phu"] + cols]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    f = appearance_features()
    print(f.describe().round(3).to_string())
