"""Bước 1: dựng bảng CLB x mùa (panel) và tính các chỉ số cho từng trụ cột.

Nguồn duy nhất: Transfermarkt (data/raw/transfermarkt). Dùng chung một hệ mã club_id
nên không cần ghép tên CLB giữa các nguồn.

Nguyên tắc chống "nhìn trước tương lai": chỉ số của mùa s chỉ dùng dữ liệu
đến hết mùa s (ngày 30/6 năm s+1).
"""
import numpy as np
import pandas as pd

from config import EUROPEAN_CUPS, FIRST_SEASON, LEAGUES, LOOKBACK, RAW, SCORE_SEASON

COVID_SEASON = 2020   # 2020/21: phần lớn trận không có khán giả
# Mùa bỏ số liệu khán giả: 2020/21 (không khán giả) và 2021/22 (mỗi nước hạn chế một mức: Anh mở hoàn toàn,
# Đức/Ý chỉ lấp ~55% sân) -> so khán giả giữa các giải trong mùa này là sai.
NO_FAN_SEASONS = [COVID_SEASON, 2021]
COVID_EXTENDED_SEASON = 2019   # 2019/20: mùa giải kéo dài tới tháng 8/2020
SQUAD_SIZE = 25       # danh sách đăng ký tối đa của UEFA / Premier League
MIN_SPELL_GAMES = 3   # HLV phải dẫn >= 3 trận liên tiếp mới tính là một "nhiệm kỳ"


def _cutoff(season: int) -> pd.Timestamp:
    """Ngày chốt cuối mùa s: 30/6 năm s+1.

    Riêng mùa 2019/20: COVID kéo dài mùa giải tới tháng 8/2020 (vòng cuối các giải 2/8, chung kết
    Champions League 23/8), nên ngày chốt là 31/8/2020: nhà đầu tư quyết định khi mùa giải đã kết thúc.
    """
    if season == COVID_EXTENDED_SEASON:
        return pd.Timestamp("2020-08-31")
    return pd.Timestamp(f"{season + 1}-06-30")


def _season_code(season: int) -> str:
    """2025 -> '25/26' (định dạng mùa trong bảng transfers)."""
    return f"{season % 100:02d}/{(season + 1) % 100:02d}"


# ---------------------------------------------------------------- đọc dữ liệu
def load_raw():
    games = pd.read_csv(
        RAW / "games.csv",
        usecols=["game_id", "competition_id", "season", "date", "home_club_id",
                 "away_club_id", "attendance", "competition_type"],
        parse_dates=["date"],
    )
    club_games = pd.read_csv(RAW / "club_games.csv")
    clubs = pd.read_csv(RAW / "clubs.csv", usecols=["club_id", "name"])
    players = pd.read_csv(RAW / "players.csv", usecols=["player_id", "date_of_birth"],
                          parse_dates=["date_of_birth"])
    valuations = pd.read_csv(RAW / "player_valuations.csv",
                             usecols=["player_id", "date", "market_value_in_eur", "current_club_id"],
                             parse_dates=["date"])
    transfers = pd.read_csv(RAW / "transfers.csv",
                            usecols=["player_id", "transfer_season", "transfer_date", "from_club_id", "to_club_id",
                                     "transfer_fee"],
                            parse_dates=["transfer_date"])
    return games, club_games, clubs, players, valuations, transfers


# ---------------------------------------------------------- thành tích giải đấu
def league_tables(games, club_games):
    """Bảng xếp hạng cuối mùa tự tính từ kết quả trận (mỗi dòng = CLB x mùa)."""
    lg = games[games.competition_id.isin(LEAGUES) & games.season.between(FIRST_SEASON, SCORE_SEASON)]
    cg = club_games.merge(lg[["game_id", "competition_id", "season", "date", "attendance"]], on="game_id")
    cg["points"] = np.select(
        [cg.own_goals > cg.opponent_goals, cg.own_goals == cg.opponent_goals], [3, 1], 0)
    cg["gd"] = cg.own_goals - cg.opponent_goals

    tab = (cg.groupby(["club_id", "season", "competition_id"])
             .agg(games=("game_id", "size"), points=("points", "sum"),
                  gd=("gd", "sum"), gf=("own_goals", "sum"))
             .reset_index())
    # Mỗi CLB chỉ giữ giải chính của mùa đó (phòng trường hợp lỗi dữ liệu)
    tab = tab.sort_values("games").drop_duplicates(["club_id", "season"], keep="last")
    tab["ppg"] = tab.points / tab.games
    tab = tab.sort_values(["competition_id", "season", "points", "gd", "gf"],
                          ascending=[True, True, False, False, False])
    tab["rank"] = tab.groupby(["competition_id", "season"]).cumcount() + 1
    n = tab.groupby(["competition_id", "season"]).club_id.transform("size")
    tab["n_clubs"] = n
    tab["league_rank_pct"] = 1 - (tab["rank"] - 1) / (n - 1)
    tab["bottom3"] = (tab["rank"] > n - 3).astype(int)

    # Khán giả sân nhà
    home = cg[cg.hosting == "Home"]
    att = home.groupby(["club_id", "season"]).attendance.agg(["mean", "max", "count", "size"])
    att["avg_attendance"] = att["mean"].where(att["count"] >= 0.5 * att["size"])
    # Sức chứa "thực tế" của mùa = trận đông khán giả nhất mùa đó. Không dùng sức chứa sân trong clubs.csv
    # vì đó là sức chứa HIỆN TẠI (sai cho CLB từng đổi sân: Tottenham, Barcelona, Everton...).
    att["peak_attendance"] = att["max"].where(att.avg_attendance.notna())
    tab = tab.merge(att[["avg_attendance", "peak_attendance"]].reset_index(), on=["club_id", "season"], how="left")
    tab.loc[tab.season.isin(NO_FAN_SEASONS), ["avg_attendance", "peak_attendance"]] = np.nan

    # Thứ tự HLV theo ngày (để đếm số lần thay HLV)
    managers = cg[["club_id", "season", "date", "own_manager_name"]].dropna()
    return tab, managers


def manager_changes(tab, managers):
    """Số lần thay HLV trong 3 mùa gần nhất (mùa s-2 .. s).

    Chỉ tính "nhiệm kỳ" thật: HLV dẫn >= MIN_SPELL_GAMES trận liên tiếp. Trợ lý ngồi thay 1-2 trận
    (HLV chính bị treo giò, tạm quyền ngắn) không tính. Ví dụ Galatasaray 2012-2015: tên trong biên bản
    đổi 15 lần (Terim bị cấm chỉ đạo nhiều trận) nhưng thực tế chỉ 3 lần thay HLV.
    Lần thay được tính vào mùa của trận đầu tiên HLV mới dẫn dắt.
    """
    m = managers.sort_values(["club_id", "date"])
    run_id = (m.own_manager_name != m.groupby("club_id").own_manager_name.shift()).cumsum()
    runs = (m.assign(run=run_id).groupby("run")
             .agg(club_id=("club_id", "first"), season=("season", "first"),
                  name=("own_manager_name", "first"), n=("date", "size")))
    runs = runs[runs.n >= MIN_SPELL_GAMES]
    # Bỏ quãng ngắt: A - (trợ lý 2 trận) - A lại là một nhiệm kỳ của A
    runs = runs[runs.name != runs.groupby("club_id").name.shift()]
    changes = runs[runs.groupby("club_id").cumcount() > 0].groupby(["season", "club_id"]).size()

    seasons = range(tab.season.min() - LOOKBACK + 1, tab.season.max() + 1)
    wide = changes.unstack("club_id").reindex(seasons).fillna(0)
    total = wide.rolling(LOOKBACK, min_periods=1).sum()
    # CLB không có tên HLV nào trong 3 mùa -> để trống thay vì 0
    seen = (managers.groupby(["season", "club_id"]).size().unstack("club_id")
                    .reindex(index=seasons, columns=wide.columns.union(tab.club_id.unique())).notna()
                    .astype(float))
    total = total.reindex(columns=seen.columns).fillna(0).where(seen.rolling(LOOKBACK, min_periods=1).max() > 0)
    out = total.stack(future_stack=True).rename("manager_changes_3y").reset_index()
    return tab.merge(out, on=["season", "club_id"], how="left")


def euro_games(games, club_games):
    """Số trận cúp châu Âu (vòng chính) mỗi mùa."""
    eg = games[games.competition_id.isin(EUROPEAN_CUPS)][["game_id", "season"]]
    return (club_games.merge(eg, on="game_id")
                      .groupby(["club_id", "season"]).size().rename("euro_games").reset_index())


# ------------------------------------------------------------ giá trị đội hình
def squad_values(valuations, players, seasons, transfers):
    """Giá trị đội hình của mọi CLB tại ngày chốt mỗi mùa.

    Với mỗi cầu thủ: lấy định giá gần nhất trong vòng 12 tháng trước ngày chốt.
    CLB của cầu thủ = CLB lúc được định giá, TRỪ KHI sau đó (và trước ngày chốt) có chuyển nhượng:
    khi đó tính cho CLB mới (giải nghệ / tự do cũng là "chuyển đi", nên rời khỏi CLB cũ).
    Mỗi CLB chỉ tính SQUAD_SIZE (25) cầu thủ giá trị nhất: mức Transfermarkt định giá cầu thủ trẻ,
    dự bị thay đổi theo năm (trung vị 30 người/CLB năm 2012, 46 năm 2022, 27 năm 2025), nên tính
    tất cả thì tuổi, % cầu thủ trẻ và tổng giá trị không so được giữa các mùa.
    """
    dob = players.set_index("player_id").date_of_birth
    tr = (transfers.dropna(subset=["transfer_date", "to_club_id"])
                   .sort_values("transfer_date")[["player_id", "transfer_date", "to_club_id"]])
    rows = []
    for s in seasons:
        cut = _cutoff(s)
        v = valuations[(valuations.date <= cut) & (valuations.date > cut - pd.Timedelta(days=365))]
        v = v.sort_values("date").drop_duplicates("player_id", keep="last")
        v = v[v.market_value_in_eur > 0]
        last_move = tr[tr.transfer_date <= cut].drop_duplicates("player_id", keep="last")
        v = v.merge(last_move, on="player_id", how="left")
        moved = v.transfer_date > v.date
        v.loc[moved, "current_club_id"] = v.loc[moved, "to_club_id"]
        v = (v.sort_values("market_value_in_eur", ascending=False)
              .groupby("current_club_id").head(SQUAD_SIZE).copy())
        v["age"] = (cut - v.player_id.map(dob)).dt.days / 365.25
        v["u23_value"] = v.market_value_in_eur.where(v.age <= 23, 0)
        g = v.groupby("current_club_id")
        top3 = g.market_value_in_eur.apply(lambda x: x.nlargest(3).sum())
        df = pd.DataFrame({
            "squad_value": g.market_value_in_eur.sum(),
            "n_valued_players": g.size(),
            "avg_age": g.age.mean(),
            "u23_value": g.u23_value.sum(),
            "top3_value": top3,
        })
        df["season"] = s
        rows.append(df.rename_axis("club_id").reset_index())
    sv = pd.concat(rows, ignore_index=True)
    sv["u23_value_share"] = sv.u23_value / sv.squad_value
    sv["star_dependence"] = sv.top3_value / sv.squad_value
    return sv[["club_id", "season", "squad_value", "n_valued_players", "avg_age",
               "u23_value_share", "star_dependence"]]


def transfer_flows(transfers, seasons):
    """Tiền bán / mua cầu thủ mỗi CLB mỗi mùa (phí không công bố tính = 0)."""
    t = transfers.copy()
    t["transfer_fee"] = t.transfer_fee.fillna(0)
    code_to_season = {_season_code(s): s for s in seasons}
    t["season"] = t.transfer_season.map(code_to_season)
    t = t.dropna(subset=["season"])
    # Bỏ giao dịch ghi cho mùa s nhưng ngày thực hiện sau ngày chốt (chuyển nhượng tương lai, cho mượn...)
    t = t[t.transfer_date <= t.season.astype(int).map(_cutoff)]
    sales = t.groupby(["from_club_id", "season"]).transfer_fee.sum().rename("sales")
    buys = t.groupby(["to_club_id", "season"]).transfer_fee.sum().rename("buys")
    sales.index.names = buys.index.names = ["club_id", "season"]
    flows = pd.concat([sales, buys], axis=1).fillna(0).reset_index()
    flows["season"] = flows.season.astype(int)
    return flows


# -------------------------------------------------------------- ghép panel
def _rolling_by_club(panel, col, func, window, min_periods=1, shift=0):
    """Áp dụng hàm cuộn theo mùa cho từng CLB, dựa trên chuỗi mùa đầy đủ."""
    wide = panel.pivot(index="season", columns="club_id", values=col)
    wide = wide.reindex(range(wide.index.min(), wide.index.max() + 1))
    if shift:
        wide = wide.shift(shift)
    res = getattr(wide.rolling(window, min_periods=min_periods), func)()
    return res.stack(future_stack=True).rename(f"_{col}_{func}").reset_index()


def build_panel() -> pd.DataFrame:
    games, club_games, clubs, players, valuations, transfers = load_raw()
    print("  Đã đọc dữ liệu Transfermarkt")

    tab, managers = league_tables(games, club_games)
    tab = manager_changes(tab, managers)
    print(f"  Bảng xếp hạng: {len(tab):,} dòng CLB x mùa")

    value_seasons = list(range(FIRST_SEASON - 2, SCORE_SEASON + 1))
    sv = squad_values(valuations, players, value_seasons, transfers)
    print(f"  Giá trị đội hình: {sv.season.nunique()} mùa")

    panel = tab.merge(sv, on=["club_id", "season"], how="left")
    panel = panel.merge(euro_games(games, club_games), on=["club_id", "season"], how="left")
    panel["euro_games"] = panel.euro_games.fillna(0)
    panel = panel.merge(transfer_flows(transfers, value_seasons), on=["club_id", "season"], how="left")
    panel[["sales", "buys"]] = panel[["sales", "buys"]].fillna(0)
    panel = panel.merge(clubs.rename(columns={"name": "club_name"}), on="club_id", how="left")
    panel["league_name"] = panel.competition_id.map(LEAGUES)

    # ---- chỉ số cuộn theo thời gian (dùng 3 mùa) ----
    # Giá trị đội hình 2 mùa trước (có thể CLB khi đó đá giải khác -> lấy từ sv)
    sv_prev = sv[["club_id", "season", "squad_value"]].copy()
    sv_prev["season"] += 2
    panel = panel.merge(sv_prev.rename(columns={"squad_value": "squad_value_prev2"}),
                        on=["club_id", "season"], how="left")
    panel["log_squad_value"] = np.log1p(panel.squad_value)
    panel["squad_value_growth_2y"] = np.log(panel.squad_value / panel.squad_value_prev2)

    for col, func, win, minp, shift, name in [
        ("euro_games", "sum", LOOKBACK, 1, 0, "euro_games_3y"),
        ("ppg", "mean", LOOKBACK, 1, 1, "ppg_prev3_mean"),
        ("ppg", "std", 5, 3, 0, "ppg_volatility"),
        ("avg_attendance", "mean", LOOKBACK, 1, 1, "att_prev3_mean"),
        ("sales", "sum", LOOKBACK, 1, 0, "sales_3y"),
        ("buys", "sum", LOOKBACK, 1, 0, "buys_3y"),
    ]:
        r = _rolling_by_club(panel, col, func, win, minp, shift)
        panel = panel.merge(r.rename(columns={r.columns[-1]: name}), on=["season", "club_id"], how="left")

    # Số mùa nằm nhóm cuối / không đá giải hạng nhất trong 3 mùa gần nhất
    in_top = panel.pivot(index="season", columns="club_id", values="bottom3")
    scares = in_top.fillna(1).rolling(LOOKBACK, min_periods=1).sum()
    scares = scares.stack().rename("relegation_scares_3y").reset_index()
    panel = panel.merge(scares, on=["season", "club_id"], how="left")

    panel["ppg_trend"] = panel.ppg - panel.ppg_prev3_mean
    panel["log_attendance"] = np.log1p(panel.avg_attendance)
    panel["stadium_fill"] = panel.avg_attendance / panel.peak_attendance
    panel["attendance_growth"] = np.log(panel.avg_attendance / panel.att_prev3_mean)
    panel["net_transfer_3y_ratio"] = (panel.sales_3y - panel.buys_3y) / panel.squad_value
    panel["sales_3y_ratio"] = panel.sales_3y / panel.squad_value

    # Sức mạnh giải: giá trị đội hình trung bình của cả giải trong mùa
    panel["league_log_avg_value"] = panel.groupby(["competition_id", "season"]).log_squad_value.transform("mean")

    # Hiệu quả: điểm/trận thực tế - điểm/trận "đáng lẽ" theo giá trị đội hình (hồi quy trong từng giải-mùa)
    def _resid(g):
        ok = g.log_squad_value.notna()
        if ok.sum() < 5:
            return pd.Series(np.nan, index=g.index)
        b, a = np.polyfit(g.log_squad_value[ok], g.ppg[ok], 1)
        return g.ppg - (a + b * g.log_squad_value)
    panel["efficiency"] = (panel.groupby(["competition_id", "season"], group_keys=False)
                                .apply(_resid, include_groups=False))

    panel = panel.sort_values(["season", "competition_id", "rank"]).reset_index(drop=True)
    return panel, sv


def future_value_growth(panel: pd.DataFrame, sv: pd.DataFrame, horizon: int) -> pd.Series:
    """Biến kiểm chứng: log(giá trị đội hình mùa s+h / mùa s). Chỉ dùng cho backtest.

    Lấy giá trị tương lai từ bảng giá trị của MỌI CLB (kể cả CLB đã xuống hạng),
    để không bỏ sót những khoản đầu tư thất bại.
    """
    fut = sv[["club_id", "season", "squad_value"]].copy()
    fut["season"] -= horizon
    m = panel[["club_id", "season", "squad_value"]].merge(
        fut.rename(columns={"squad_value": "future_value"}), on=["club_id", "season"], how="left")
    return pd.Series(np.log(m.future_value / m.squad_value).values, index=panel.index)


def build_panel_full():
    """Bảng CLB x mùa ĐẦY ĐỦ = build_panel() + các chỉ số mới của Giai đoạn 2
    (Elo, dữ liệu ra sân, giải đấu và tỷ giá, thương hiệu Wikipedia)."""
    from elo import build_elo
    from giai_dau import fx_risk, league_competition
    from ra_san import appearance_features
    panel, sv = build_panel()
    elo, _ = build_elo(sv, _cutoff)
    p = (panel.merge(elo, on=["club_id", "season"], how="left")
              .merge(appearance_features(), on=["club_id", "season"], how="left")
              .merge(league_competition(panel), on=["competition_id", "season"], how="left")
              .merge(fx_risk(panel, _cutoff), on=["competition_id", "season"], how="left"))
    try:
        from thuong_hieu import brand_features
        p = p.merge(brand_features(panel), on=["club_id", "season"], how="left")
    except FileNotFoundError:
        print("  (chưa có dữ liệu Wikipedia -> bỏ qua chỉ số Thương hiệu)")
    print(f"  Thêm chỉ số Giai đoạn 2: {p.shape[1] - panel.shape[1]} cột")
    return p, sv
