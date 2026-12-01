from pathlib import Path
from urllib.parse import quote
import base64
import mimetypes

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


DATA_FILE = Path(__file__).with_name("ball_by_ball_ipl.csv")
TEAM_LOGO_DIR = Path(__file__).with_name("assets") / "team_logos"
TEAM_ALIASES = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiant": "Rising Pune Supergiants",
}
TEAM_BRANDS = {
    "Chennai Super Kings": ("CSK", "#f4bb23", "#122d52"),
    "Deccan Chargers": ("DC", "#a9212e", "#f4f0e8"),
    "Delhi Capitals": ("DC", "#d52b37", "#142b56"),
    "Gujarat Lions": ("GL", "#ec7c28", "#263b69"),
    "Gujarat Titans": ("GT", "#77a4b5", "#16283e"),
    "Kochi Tuskers Kerala": ("KTK", "#e96140", "#243a6b"),
    "Kolkata Knight Riders": ("KKR", "#8d69aa", "#e4c55b"),
    "Lucknow Super Giants": ("LSG", "#56a6c4", "#e76a3a"),
    "Mumbai Indians": ("MI", "#2260aa", "#d2a943"),
    "Pune Warriors": ("PW", "#477da1", "#f2f2f2"),
    "Punjab Kings": ("PBKS", "#d84045", "#d3c9b6"),
    "Rajasthan Royals": ("RR", "#df6caa", "#5d4493"),
    "Rising Pune Supergiants": ("RPS", "#8d5c93", "#c9c9d0"),
    "Royal Challengers Bengaluru": ("RCB", "#c83a32", "#252832"),
    "Sunrisers Hyderabad": ("SRH", "#ef792b", "#23282d"),
}
TEAM_PHASE_COLORS = {
    "Chennai Super Kings": "#D5A000",
    "Deccan Chargers": "#B23A48",
    "Delhi Capitals": "#2457A6",
    "Gujarat Lions": "#7A9E35",
    "Gujarat Titans": "#22A6A1",
    "Kochi Tuskers Kerala": "#8C5BB5",
    "Kolkata Knight Riders": "#5B3A91",
    "Lucknow Super Giants": "#41A6D9",
    "Mumbai Indians": "#2368B2",
    "Pune Warriors": "#657F9A",
    "Punjab Kings": "#D04452",
    "Rajasthan Royals": "#C84C91",
    "Rising Pune Supergiants": "#7048A8",
    "Royal Challengers Bengaluru": "#8B3B32",
    "Sunrisers Hyderabad": "#E46C35",
}
TEAM_LOGO_CODES = {
    "Chennai Super Kings": "CSK",
    "Delhi Capitals": "DC",
    "Gujarat Titans": "GT",
    "Kolkata Knight Riders": "KKR",
    "Lucknow Super Giants": "LSG",
    "Mumbai Indians": "MI",
    "Punjab Kings": "PBKS",
    "Rajasthan Royals": "RR",
    "Royal Challengers Bengaluru": "RCB",
    "Sunrisers Hyderabad": "SRH",
}
TEAM_LOCAL_LOGOS = {
    "Rising Pune Supergiants": "raising_pune_supergaints.jpeg",
    "Gujarat Lions": "gujrat_lions.jpeg",
    "Kochi Tuskers Kerala": "kochi_tusker_kerala.jpeg",
    "Pune Warriors": "pune_warriors.jpeg",
    "Delhi Capitals": "delhi_capitals.png",
    "Deccan Chargers": "deccan_chargers.jpeg",
}
TEAM_HOME_VENUES = {
    "Chennai Super Kings": {"MA Chidambaram Stadium"},
    "Deccan Chargers": {"Rajiv Gandhi International Stadium"},
    "Delhi Capitals": {"Arun Jaitley Stadium", "Feroz Shah Kotla"},
    "Gujarat Lions": {"Saurashtra Cricket Association Stadium", "Green Park"},
    "Gujarat Titans": {"Narendra Modi Stadium"},
    "Kochi Tuskers Kerala": {"Nehru Stadium", "Holkar Cricket Stadium"},
    "Kolkata Knight Riders": {"Eden Gardens"},
    "Lucknow Super Giants": {"Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium"},
    "Mumbai Indians": {"Wankhede Stadium"},
    "Pune Warriors": {"Subrata Roy Sahara Stadium", "Maharashtra Cricket Association Stadium", "Dr DY Patil Sports Academy"},
    "Punjab Kings": {"Punjab Cricket Association IS Bindra Stadium", "Punjab Cricket Association Stadium", "Himachal Pradesh Cricket Association Stadium"},
    "Rajasthan Royals": {"Sawai Mansingh Stadium", "Barsapara Cricket Stadium"},
    "Rising Pune Supergiants": {"Maharashtra Cricket Association Stadium", "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium"},
    "Royal Challengers Bengaluru": {"M Chinnaswamy Stadium"},
    "Sunrisers Hyderabad": {"Rajiv Gandhi International Stadium"},
}
PALETTE = {"orange": "#e75b38", "green": "#347762", "lime": "#b8d767", "ink": "#172620", "muted": "#748078"}
NON_BOWLER_WICKETS = {
    "run out", "retired hurt", "retired out", "obstructing the field", "hit the ball twice"
}


st.set_page_config(
    page_title="Boundary | IPL Atlas",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def apply_style():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap');
        :root { color-scheme:light; --ink:#172620; --muted:#748078; --paper:#f2f5f1; --orange:#e75b38; --green:#347762; --line:#dce3dd; }
        .stApp { color-scheme:light; background:var(--paper); color:var(--ink); font-family:'DM Sans',sans-serif; }
        [data-testid="stHeader"] { background:transparent; }
        [data-testid="stMainBlockContainer"] { max-width:1440px; padding-top:1.1rem; padding-bottom:3rem; }
        h1,h2,h3 { font-family:'Barlow Condensed','Arial Narrow',sans-serif !important; letter-spacing:0 !important; color:var(--ink); }
        h1 { font-size:3.25rem !important; line-height:.98 !important; }
        h2 { font-size:2rem !important; }
        h3 { font-size:1.35rem !important; }
        [data-testid="stMetric"] { padding:1rem 1.05rem; border:1px solid var(--line); background:rgba(255,255,255,.76); }
        [data-testid="stMetricLabel"] p { color:var(--muted); text-transform:uppercase; font-size:.68rem; letter-spacing:.09em; }
        [data-testid="stMetricValue"] { font-family:'Barlow Condensed',sans-serif; font-size:2rem; }
        [data-testid="stTabs"] [role="tablist"] { gap:1.5rem; border-bottom:1px solid var(--line); }
        [data-testid="stTabs"] button[role="tab"] { padding:0.8rem .15rem; }
        [data-testid="stTabs"] button[role="tab"] p { color:var(--muted) !important; opacity:1 !important; font-weight:650; }
        [data-testid="stTabs"] button[aria-selected="true"] { color:var(--ink); border-bottom-color:var(--orange); }
        [data-testid="stTabs"] button[aria-selected="true"] p { color:var(--orange) !important; }
        [data-testid="stSelectbox"] label, [data-testid="stRadio"] label { color:var(--muted) !important; font-size:.77rem; font-weight:700; }
        [data-testid="stSelectbox"] [role="combobox"], [data-baseweb="select"] > div { color:var(--ink) !important; background:#fff !important; border-color:var(--line) !important; }
        [data-baseweb="popover"] [role="option"] { color:var(--ink) !important; background:#fff !important; }
        [data-testid="stVerticalBlockBorderWrapper"] { border-radius:3px; border-color:var(--line); background:rgba(255,255,255,.63); }
        .masthead { display:flex; justify-content:space-between; align-items:center; padding:.15rem 0 .9rem; border-bottom:1px solid var(--line); margin-bottom:1.1rem; }
        .brand { font-family:'Barlow Condensed',sans-serif; font-size:1.15rem; font-weight:800; letter-spacing:.07em; }
        .brand span { color:var(--orange); }
        .brand small { color:var(--muted); font:600 .58rem 'DM Sans',sans-serif; letter-spacing:.12em; margin-left:.45rem; }
        .kicker { color:#e5eee7; font-size:.65rem; font-weight:700; letter-spacing:.15em; text-transform:uppercase; }
        .hero { min-height:225px; display:flex; flex-direction:column; justify-content:center; padding:2.2rem 2.3rem; color:#fff; background:linear-gradient(90deg,rgba(13,39,31,.91),rgba(15,43,34,.50)),url('https://images.unsplash.com/photo-1540747913346-19e32dc3e97e?auto=format&fit=crop&w=1800&q=85') center 48%/cover; }
        .hero h1 { color:#fff !important; margin:.65rem 0 .25rem; }
        .hero h1 em { color:#d7f36a; font-style:normal; }
        .hero p { color:#e3ebe5; margin:0; }
        .section-intro { color:var(--muted); font-size:.87rem; margin-top:-.65rem; margin-bottom:1.2rem; }
        .profile-card { display:flex; align-items:center; gap:1rem; min-height:130px; padding:1rem; border:1px solid var(--line); background:rgba(255,255,255,.76); }
        .profile-avatar { width:92px; height:92px; flex:0 0 92px; display:grid; place-items:center; color:white; font:700 2rem 'Barlow Condensed',sans-serif; border-radius:50%; border:3px solid white; box-shadow:0 0 0 1px var(--line); }
        .profile-avatar img { width:100%; height:100%; object-fit:cover; border-radius:50%; }
        .profile-meta { color:var(--muted); font-size:.74rem; line-height:1.65; }
        .team-emblem { width:102px; height:102px; display:grid; place-items:center; border-radius:50%; font:800 1.65rem 'Barlow Condensed',sans-serif; border:4px solid rgba(255,255,255,.88); box-shadow:0 0 0 1px var(--line); }
        .team-emblem img { width:100%; height:100%; padding:7px; object-fit:contain; }
        .team-emblem.has-logo { width:120px; height:110px; padding:6px; border-radius:3px; background:#fff !important; }
        .team-emblem.has-logo img { padding:0; }
        .note { padding:.7rem .9rem; background:#e7edda; border-left:3px solid var(--green); color:#47574d; font-size:.77rem; }
        .stCaption { color:var(--muted); }
        @media(max-width:700px) { h1 { font-size:2.6rem !important; } .hero { min-height:185px; padding:1.4rem; } .brand small { display:none; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner="Reading and organizing the ball-by-ball scorebook...")
def load_statistics(path_string, file_mtime_ns=None):
    raw = pd.read_csv(path_string, low_memory=False)
    raw = raw.loc[:, ~raw.columns.astype(str).str.startswith("Unnamed:")].copy()
    raw["Date"] = pd.to_datetime(raw["Date"], errors="coerce")
    raw["Year"] = raw["Date"].dt.year.astype("Int64")
    raw["Batting Team"] = raw["Bat First"].where(raw["Innings"].eq(1), raw["Bat Second"])
    raw["Bowling Team"] = raw["Bat Second"].where(raw["Innings"].eq(1), raw["Bat First"])
    raw["Batting Team"] = raw["Batting Team"].replace(TEAM_ALIASES)
    raw["Bowling Team"] = raw["Bowling Team"].replace(TEAM_ALIASES)

    numeric = [
        "Batter Runs", "Extra Runs", "Runs From Ball", "Wicket", "Innings Runs",
        "Innings Wickets", "Batter Balls Faced", "Bowler Runs Conceded", "Valid Ball",
    ]
    for column in numeric:
        raw[column] = pd.to_numeric(raw[column], errors="coerce").fillna(0)
    raw["Over"] = pd.to_numeric(raw["Over"], errors="coerce").fillna(0)

    dismissed = raw["Player Out"].fillna("").astype(str).str.strip()
    method = raw["Method"].fillna("").astype(str).str.lower().str.strip()
    raw["Batter Out"] = (dismissed.eq(raw["Batter"].fillna("")) & method.ne("retired hurt")).astype("int8")
    raw["Bowler Wicket"] = (raw["Wicket"].gt(0) & ~method.isin(NON_BOWLER_WICKETS)).astype("int8")
    raw["Four"] = raw["Batter Runs"].eq(4).astype("int8")
    raw["Six"] = raw["Batter Runs"].eq(6).astype("int8")
    raw["Batting Dot"] = (raw["Batter Runs"].eq(0) & raw["Valid Ball"].eq(1)).astype("int8")
    raw["Bowling Dot"] = (raw["Bowler Runs Conceded"].eq(0) & raw["Valid Ball"].eq(1)).astype("int8")
    raw["NoBall"] = raw["Extra Type"].fillna("").astype(str).str.contains("noballs", case=False).astype("int8")
    raw["Batter Faced Ball"] = (~raw["Extra Type"].fillna("").astype(str).str.contains("wides", case=False)).astype("int8")
    raw["Phase"] = pd.cut(
        raw["Over"], bins=[0, 6, 15, 20], labels=["Powerplay", "Middle overs", "Death overs"],
        include_lowest=True,
    )
    outcome_labels = {0: "Dot", 1: "1 run", 2: "2 runs", 3: "3 runs", 4: "Four", 6: "Six"}
    raw["Ball outcome"] = raw["Runs From Ball"].map(outcome_labels).fillna("5+ / extras")

    phase_batting = raw.groupby(["Year", "Batting Team", "Phase"], observed=True).agg(
        Runs=("Runs From Ball", "sum"), Balls=("Valid Ball", "sum"),
        Fours=("Four", "sum"), Sixes=("Six", "sum"),
    ).reset_index()
    phase_batting["Run rate"] = phase_batting["Runs"].mul(6).div(phase_batting["Balls"].replace(0, pd.NA)).fillna(0)
    phase_batting["Boundary %"] = phase_batting["Fours"].add(phase_batting["Sixes"]).mul(100).div(phase_batting["Balls"].replace(0, pd.NA)).fillna(0)

    batter_phase = raw.groupby(
        ["Batter", "Batting Team", "Year", "Phase"], observed=True,
    ).agg(PlayerRuns=("Batter Runs", "sum")).reset_index()
    team_phase_batter_runs = raw.groupby(
        ["Batting Team", "Year", "Phase"], observed=True,
    )["Batter Runs"].sum().rename("TeamRuns").reset_index()

    phase_bowling = raw.groupby(["Year", "Bowling Team", "Phase"], observed=True).agg(
        Wickets=("Bowler Wicket", "sum"), RunsConceded=("Bowler Runs Conceded", "sum"), Balls=("Valid Ball", "sum"),
    ).reset_index()
    phase_bowling["Economy"] = phase_bowling["RunsConceded"].mul(6).div(phase_bowling["Balls"].replace(0, pd.NA)).fillna(0)

    yearly_team_extras = raw.groupby(["Year", "Bowling Team"], observed=True).agg(
        ExtrasRuns=("Extra Runs", "sum"), NoBalls=("NoBall", "sum"),
    ).reset_index()

    outcome_counts = raw.groupby(["Year", "Batting Team", "Phase", "Ball outcome"], observed=True).size().rename("Deliveries").reset_index()
    outcome_counts["Percentage"] = outcome_counts["Deliveries"].div(
        outcome_counts.groupby(["Year", "Batting Team", "Phase"], observed=True)["Deliveries"].transform("sum").replace(0, pd.NA)
    ).mul(100).fillna(0)

    trajectory_over = raw.groupby(["Match ID", "Innings", "Batting Team", "Year", "Over"], observed=True).agg(
        OverRuns=("Runs From Ball", "sum"),
    ).reset_index().sort_values(["Match ID", "Innings", "Over"])
    trajectory_over["Cumulative runs"] = trajectory_over.groupby(["Match ID", "Innings"], observed=True)["OverRuns"].cumsum()

    batting_keys = ["Batter", "Batting Team", "Match ID", "Innings", "Year"]
    batting_innings = raw.groupby(batting_keys, observed=True).agg(
        Runs=("Batter Runs", "sum"),
        Balls=("Batter Balls Faced", "max"),
        Fours=("Four", "sum"),
        Sixes=("Six", "sum"),
        Dots=("Batting Dot", "sum"),
        Outs=("Batter Out", "sum"),
    ).reset_index()
    batting_innings["NotOuts"] = batting_innings["Outs"].eq(0).astype("int8")
    batting_innings["Ducks"] = (batting_innings["Runs"].eq(0) & batting_innings["Outs"].gt(0)).astype("int8")
    batting_innings["ThirtyPlus"] = batting_innings["Runs"].between(30, 49).astype("int8")
    batting_innings["Fifties"] = batting_innings["Runs"].between(50, 99).astype("int8")
    batting_innings["Hundreds"] = batting_innings["Runs"].ge(100).astype("int8")

    batter_innings_by_venue = raw.groupby(
        ["Batter", "Venue", "Match ID", "Innings", "Year"], observed=True,
    ).agg(
        Runs=("Batter Runs", "sum"),
        BallsFaced=("Batter Balls Faced", "max"),
    ).reset_index()
    batter_venue = batter_innings_by_venue.groupby(
        ["Batter", "Venue"], observed=True,
    ).agg(
        Runs=("Runs", "sum"),
        BallsFaced=("BallsFaced", "sum"),
        Innings=("Match ID", "size"),
        Matches=("Match ID", "nunique"),
        Seasons=("Year", "nunique"),
    ).reset_index()

    batter_bowler_keys = ["Batter", "Bowler", "Match ID", "Innings", "Year"]
    batter_bowler = raw.groupby(batter_bowler_keys, observed=True).agg(
        Runs=("Batter Runs", "sum"),
        BallsFaced=("Batter Faced Ball", "sum"),
        Dismissals=("Batter Out", "sum"),
    ).reset_index()

    bowling_keys = ["Bowler", "Bowling Team", "Match ID", "Innings", "Year"]
    bowling_innings = raw.groupby(bowling_keys, observed=True).agg(
        RunsConceded=("Bowler Runs Conceded", "sum"),
        Balls=("Valid Ball", "sum"),
        Wickets=("Bowler Wicket", "sum"),
        Dots=("Bowling Dot", "sum"),
        FoursConceded=("Four", "sum"),
        SixesConceded=("Six", "sum"),
    ).reset_index()

    over_keys = ["Bowler", "Bowling Team", "Match ID", "Innings", "Year", "Over"]
    overs = raw.groupby(over_keys, observed=True).agg(
        LegalBalls=("Valid Ball", "sum"),
        RunsConceded=("Bowler Runs Conceded", "sum"),
    ).reset_index()
    maidens = overs.assign(Maidens=((overs["LegalBalls"].eq(6)) & overs["RunsConceded"].eq(0)).astype("int8"))
    maiden_totals = maidens.groupby(bowling_keys, observed=True)["Maidens"].sum().reset_index()
    bowling_innings = bowling_innings.merge(maiden_totals, on=bowling_keys, how="left")
    bowling_innings["FourWicketHauls"] = bowling_innings["Wickets"].ge(4).astype("int8")
    bowling_innings["FiveWicketHauls"] = bowling_innings["Wickets"].ge(5).astype("int8")

    bowler_phase_career = raw.groupby(["Bowler", "Phase"], observed=True).agg(
        RunsConceded=("Bowler Runs Conceded", "sum"),
        Balls=("Valid Ball", "sum"),
        Wickets=("Bowler Wicket", "sum"),
        Matches=("Match ID", "nunique"),
    ).reset_index()

    bowler_batter = raw.groupby(["Bowler", "Batter"], observed=True).agg(
        RunsConceded=("Bowler Runs Conceded", "sum"),
        Balls=("Valid Ball", "sum"),
        Wickets=("Bowler Wicket", "sum"),
        Matches=("Match ID", "nunique"),
    ).reset_index()

    bowler_venue = raw.groupby(["Bowler", "Venue", "Match ID"], observed=True).agg(
        RunsConceded=("Bowler Runs Conceded", "sum"),
        Balls=("Valid Ball", "sum"),
        Wickets=("Bowler Wicket", "sum"),
    ).reset_index().groupby(["Bowler", "Venue"], observed=True).agg(
        RunsConceded=("RunsConceded", "sum"),
        Balls=("Balls", "sum"),
        Wickets=("Wickets", "sum"),
        Matches=("Match ID", "nunique"),
    ).reset_index()

    match_info = raw.sort_values("Date").drop_duplicates("Match ID")[
        ["Match ID", "Date", "Year", "Venue", "Winner", "Bat First", "Bat Second"]
    ].copy()
    match_info["Winner"] = match_info["Winner"].replace(TEAM_ALIASES)
    match_info["Bat First"] = match_info["Bat First"].replace(TEAM_ALIASES)
    match_info["Bat Second"] = match_info["Bat Second"].replace(TEAM_ALIASES)
    match_info["Home Team"] = None
    match_info["Away Team"] = None
    for index, match in match_info.iterrows():
        venue = match["Venue"]
        participants = [match["Bat First"], match["Bat Second"]]
        home_candidates = [
            participant for participant in participants
            if venue in TEAM_HOME_VENUES.get(participant, set())
        ]
        if len(home_candidates) == 1:
            home_team = home_candidates[0]
            away_team = next(participant for participant in participants if participant != home_team)
            match_info.at[index, "Home Team"] = home_team
            match_info.at[index, "Away Team"] = away_team
    innings_scores = raw.groupby(["Match ID", "Innings", "Year", "Batting Team"], observed=True).agg(
        Score=("Innings Runs", "max"), Wickets=("Innings Wickets", "max"),
    ).reset_index()
    return (
        batting_innings, bowling_innings, match_info, innings_scores,
        phase_batting, phase_bowling, outcome_counts, trajectory_over,
        yearly_team_extras, batter_bowler, batter_phase, team_phase_batter_runs,
        batter_venue, bowler_phase_career, bowler_batter, bowler_venue,
    )


def career_table(frame, player_column, team_column, stat_columns):
    if frame.empty:
        return pd.DataFrame()
    agg = {column: (column, "sum") for column in stat_columns}
    agg["Innings"] = ("Match ID", "size")
    agg["Matches"] = ("Match ID", "nunique")
    agg["Teams"] = (team_column, "nunique")
    return frame.groupby(player_column, observed=True).agg(**agg).reset_index()


def batter_careers(batting):
    careers = career_table(
        batting, "Batter", "Batting Team",
        ["Runs", "Balls", "Fours", "Sixes", "Dots", "Outs", "NotOuts", "Ducks", "ThirtyPlus", "Fifties", "Hundreds"],
    )
    high_scores = batting.groupby("Batter", observed=True)["Runs"].max().rename("HighScore")
    return careers.join(high_scores, on="Batter").sort_values(["Runs", "Balls"], ascending=False)


def bowler_careers(bowling):
    return career_table(
        bowling, "Bowler", "Bowling Team",
        ["RunsConceded", "Balls", "Wickets", "Dots", "FoursConceded", "SixesConceded", "Maidens", "FourWicketHauls", "FiveWicketHauls"],
    ).sort_values(["Wickets", "RunsConceded"], ascending=[False, True])


def classify_player_roles(batting, bowling):
    batter_stats = batter_careers(batting).rename(columns={"Batter": "Player"})
    bowler_stats = bowler_careers(bowling).rename(columns={"Bowler": "Player"})
    combined = batter_stats.merge(bowler_stats, on="Player", how="outer", suffixes=("_bat", "_bowl")).fillna(0)

    established_batter = combined["Runs"].ge(300) & combined["Balls_bat"].ge(250)
    established_bowler = combined["Wickets"].ge(10) & combined["Balls_bowl"].ge(300)
    all_rounders = combined[established_batter & established_bowler].sort_values(
        ["Runs", "Wickets"], ascending=False,
    ).head(100)
    batters = combined[established_batter & ~established_bowler].sort_values(
        ["Runs", "Balls_bat"], ascending=False,
    ).head(100)
    bowlers = combined[established_bowler & ~established_batter].sort_values(
        ["Wickets", "Balls_bowl"], ascending=False,
    ).head(100)
    return {"Batsmen": batters, "Bowlers": bowlers, "All-rounders": all_rounders}


def batting_seasons(batting, player_column="Batter"):
    if batting.empty:
        return pd.DataFrame()
    result = batting.groupby([player_column, "Year"], observed=True).agg(
        Runs=("Runs", "sum"), HighScore=("Runs", "max"), Balls=("Balls", "sum"), Fours=("Fours", "sum"),
        Sixes=("Sixes", "sum"), Dots=("Dots", "sum"), Outs=("Outs", "sum"), NotOuts=("NotOuts", "sum"),
        Ducks=("Ducks", "sum"), ThirtyPlus=("ThirtyPlus", "sum"), Fifties=("Fifties", "sum"), Hundreds=("Hundreds", "sum"),
        Innings=("Match ID", "size"), Matches=("Match ID", "nunique"),
    ).reset_index()
    result["Average"] = result["Runs"].div(result["Outs"].replace(0, pd.NA)).fillna(result["Runs"])
    result["Strike Rate"] = result["Runs"].div(result["Balls"].replace(0, pd.NA)).mul(100).fillna(0)
    return result


def bowling_seasons(bowling, player_column="Bowler"):
    if bowling.empty:
        return pd.DataFrame()
    result = bowling.groupby([player_column, "Year"], observed=True).agg(
        RunsConceded=("RunsConceded", "sum"), Balls=("Balls", "sum"), Wickets=("Wickets", "sum"),
        Dots=("Dots", "sum"), Maidens=("Maidens", "sum"), FoursConceded=("FoursConceded", "sum"),
        SixesConceded=("SixesConceded", "sum"), FourWicketHauls=("FourWicketHauls", "sum"),
        FiveWicketHauls=("FiveWicketHauls", "sum"), Innings=("Match ID", "size"), Matches=("Match ID", "nunique"),
    ).reset_index()
    result["Overs"] = result["Balls"] / 6 
    result["Economy"] = result["RunsConceded"].mul(6).div(result["Balls"].replace(0, pd.NA)).fillna(0)
    result["Average"] = result["RunsConceded"].div(result["Wickets"].replace(0, pd.NA)).fillna(0)
    result["Strike Rate"] = result["Balls"].div(result["Wickets"].replace(0, pd.NA)).fillna(0)
    return result


def plotly_style(fig, height=300):
    fig.update_layout(
        height=height + 30,
        margin=dict(l=18, r=18, t=68, b=78),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=PALETTE["ink"], size=11),
        title={"x": 0.02, "xanchor": "left", "y": 0.98, "yanchor": "top", "font": {"size": 14}},
        legend=dict(orientation="h", y=-0.25, yanchor="top", x=0, xanchor="left"),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, linecolor="#dce3dd", tickfont=dict(size=10))
    fig.update_yaxes(gridcolor="#e5eae5", zeroline=False, tickfont=dict(size=10))
    return fig


def yearly_line(frame, x, y, title=None, color=None, color_discrete_sequence=None):
    if frame.empty:
        st.info("No data for this selection.")
        return
    fig = px.line(
        frame.sort_values(x), x=x, y=y, color=color,
        markers=True, title=title,
        color_discrete_sequence=color_discrete_sequence or [PALETTE["green"], PALETTE["orange"], "#9bb64b"],
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=7))
    st.plotly_chart(plotly_style(fig), width="stretch")


def annotated_heatmap(x_labels, y_labels, values, title, normalize="row", height=320):
    matrix = pd.DataFrame(values, index=y_labels, columns=x_labels, dtype="float64")
    if normalize == "row":
        scale = matrix.max(axis=1).replace(0, 1)
        colors = matrix.div(scale, axis=0)
    else:
        scale = matrix.max(axis=0).replace(0, 1)
        colors = matrix.div(scale, axis=1)
    annotations = [[f"{value:,.1f}" if value % 1 else f"{value:,.0f}" for value in row] for row in matrix.to_numpy()]
    figure = go.Figure(go.Heatmap(
        z=colors.to_numpy(),
        x=[str(label) for label in x_labels],
        y=[str(label) for label in y_labels],
        text=annotations,
        texttemplate="%{text}",
        textfont={"size": 10, "color": PALETTE["ink"]},
        colorscale=[[0, "#f1f4ed"], [0.5, "#c9dd9a"], [1, PALETTE["green"]]],
        zmin=0,
        zmax=1,
        colorbar={"title": "Relative"},
        hovertemplate="%{y}<br>%{x}: %{text}<extra></extra>",
    ))
    figure.update_layout(title=title, yaxis_autorange="reversed")
    return plotly_style(figure, height)


def outcome_phase_heatmap(outcomes, title):
    phase_order = ["Powerplay", "Middle overs", "Death overs"]
    outcome_order = ["Dot", "1 run", "2 runs", "3 runs", "Four", "Six", "5+ / extras"]
    phase_totals = outcomes.groupby(["Phase", "Ball outcome"], observed=True)["Deliveries"].sum().reset_index()
    phase_totals["Percentage"] = phase_totals["Deliveries"].div(
        phase_totals.groupby("Phase", observed=True)["Deliveries"].transform("sum").replace(0, pd.NA)
    ).mul(100).fillna(0)
    matrix = phase_totals.pivot(index="Phase", columns="Ball outcome", values="Percentage")
    matrix = matrix.reindex(index=phase_order, columns=outcome_order, fill_value=0).fillna(0)
    figure = go.Figure(go.Heatmap(
        z=matrix.to_numpy(),
        x=matrix.columns.tolist(),
        y=matrix.index.tolist(),
        text=[[f"{value:.1f}%" for value in row] for row in matrix.to_numpy()],
        texttemplate="%{text}",
        textfont={"size": 10, "color": PALETTE["ink"]},
        colorscale=[[0, "#f1f4ed"], [0.5, "#d7e7be"], [1, "#397f67"]],
        colorbar={"title": "% of balls"},
        hovertemplate="%{y}<br>%{x}: %{z:.1f}%<extra></extra>",
    ))
    figure.update_layout(title=title, xaxis_title="Ball outcome", yaxis_title="Innings phase")
    return plotly_style(figure, 300)


def innings_trajectory_chart(team_deliveries, title):
    if team_deliveries.empty:
        st.info("No innings trajectories for this team.")
        return
    summary = team_deliveries.groupby("Over")["Cumulative runs"].agg(
        Low=lambda values: values.quantile(.1),
        Median="median",
        High=lambda values: values.quantile(.9),
        Innings="count",
    ).reset_index()
    figure = go.Figure()
    figure.add_trace(go.Scatter(
        x=summary["Over"], y=summary["High"], mode="lines", line={"width": 0},
        showlegend=False, hoverinfo="skip",
    ))
    figure.add_trace(go.Scatter(
        x=summary["Over"], y=summary["Low"], mode="lines", line={"width": 0},
        fill="tonexty", fillcolor="rgba(55,120,100,.16)", name="10th–90th percentile",
        hoverinfo="skip",
    ))
    figure.add_trace(go.Scatter(
        x=summary["Over"], y=summary["Median"], mode="lines+markers",
        line={"color": PALETTE["green"], "width": 3}, marker={"size": 6},
        name="Median innings",
        customdata=summary[["Low", "High", "Innings"]],
        hovertemplate="Over %{x}<br>Median: %{y:.0f}<br>10th–90th: %{customdata[0]:.0f}–%{customdata[1]:.0f}<br>Innings: %{customdata[2]}<extra></extra>",
    ))
    figure.update_layout(title=title, xaxis_title="Over", yaxis_title="Cumulative runs", hovermode="x")
    return plotly_style(figure, 350)


def player_dependency_chart(frame, player_column, value_column, metric_label, title, team_color):
    if frame.empty or frame[value_column].sum() == 0:
        st.info(f"No {metric_label.lower()} data for this team.")
        return

    yearly = frame.groupby(["Year", player_column], observed=True)[value_column].sum().reset_index()
    top_players = (
        yearly.groupby(player_column, observed=True)[value_column]
        .sum().nlargest(4).index.tolist()
    )
    yearly_totals = yearly.groupby("Year", observed=True)[value_column].sum()
    yearly["Contributor"] = yearly[player_column].where(yearly[player_column].isin(top_players), "Others")
    shares = yearly.groupby(["Year", "Contributor"], observed=True)[value_column].sum().unstack(fill_value=0)
    contributors = [name for name in top_players if name in shares.columns]
    if "Others" in shares.columns:
        contributors.append("Others")
    shares = shares.reindex(columns=contributors, fill_value=0)
    shares = shares.div(yearly_totals.reindex(shares.index), axis=0).mul(100).fillna(0)

    palette = [team_color, "#278C8C", "#E17C3A", "#8065A9", "#A7B0B5"]
    figure = go.Figure()
    for index, contributor in enumerate(contributors):
        figure.add_trace(go.Scatter(
            x=shares.index.astype(int).tolist(),
            y=shares[contributor].tolist(),
            name=contributor,
            mode="lines",
            stackgroup="contribution",
            line={"width": 1.4, "color": palette[index % len(palette)]},
            hovertemplate=f"Season %{{x}}<br>{contributor}: %{{y:.1f}}%<extra></extra>",
        ))
    figure.update_layout(
        title=title,
        xaxis_title="Season",
        yaxis_title=f"Share of team {metric_label.lower()} (%)",
        yaxis={"range": [0, 100], "ticksuffix": "%"},
        hovermode="x unified",
        legend={"title": "Contributor", "orientation": "h", "y": -0.22, "x": 0},
    )
    st.plotly_chart(plotly_style(figure, 390), width="stretch")
    st.caption(
        f"Each season sums to 100%. Named contributors are the top four {metric_label.lower()} producers "
        "across this team's history; Others combines the remaining players. A larger share indicates greater reliance."
    )


def home_away_comparison(matches, innings_scores, team):
    classified = matches.dropna(subset=["Home Team", "Away Team"]).copy()
    if classified.empty:
        st.info("No home/away matches could be classified from the configured home venues.")
        return

    team_matches = classified[
        classified["Home Team"].eq(team) | classified["Away Team"].eq(team)
    ].copy()
    if team_matches.empty:
        st.info(f"No home/away matches could be classified for {team}.")
        return

    home_games = team_matches[team_matches["Home Team"].eq(team)][["Match ID", "Home Team", "Away Team", "Winner"]].rename(
        columns={"Home Team": "Team", "Away Team": "Opponent"}
    )
    home_games["Site"] = "Home"
    away_games = team_matches[team_matches["Away Team"].eq(team)][["Match ID", "Away Team", "Home Team", "Winner"]].rename(
        columns={"Away Team": "Team", "Home Team": "Opponent"}
    )
    away_games["Site"] = "Away"
    games = pd.concat([home_games, away_games], ignore_index=True)
    games["Decided"] = games["Winner"].eq(games["Team"]) | games["Winner"].eq(games["Opponent"])
    games["Won"] = games["Winner"].eq(games["Team"])

    score_lookup = innings_scores.groupby(["Match ID", "Batting Team"], observed=True)["Score"].max().reset_index()
    own_scores = score_lookup.rename(columns={"Batting Team": "Team", "Score": "Runs for"})
    opponent_scores = score_lookup.rename(columns={"Batting Team": "Opponent", "Score": "Runs against"})
    games = games.merge(own_scores, on=["Match ID", "Team"], how="left")
    games = games.merge(opponent_scores, on=["Match ID", "Opponent"], how="left")

    summary = games.groupby(["Team", "Site"], observed=True).agg(
        Games=("Match ID", "nunique"),
        Decided=("Decided", "sum"),
        Wins=("Won", "sum"),
        AverageScored=("Runs for", "mean"),
        AverageConceded=("Runs against", "mean"),
    ).reset_index()
    summary["Win rate"] = summary["Wins"].mul(100).div(summary["Decided"].replace(0, pd.NA))
    summary = summary.set_index("Site").reindex(["Home", "Away"]).reset_index()
    if summary["Win rate"].isna().any():
        st.info(f"Not enough decided matches at both home and away venues to compare {team}.")
        return

    win_delta = summary.loc[summary["Site"].eq("Home"), "Win rate"].iloc[0] - summary.loc[summary["Site"].eq("Away"), "Win rate"].iloc[0]
    summary["Losses"] = summary["Decided"] - summary["Wins"]
    summary["Win %"] = summary["Wins"].mul(100).div(summary["Decided"])
    summary["Loss %"] = summary["Losses"].mul(100).div(summary["Decided"])
    st.subheader(f"Home vs away performance · {team}")
    st.caption(
        f"Decided-match win rate: home {summary.loc[summary['Site'].eq('Home'), 'Win rate'].iloc[0]:.1f}% · "
        f"away {summary.loc[summary['Site'].eq('Away'), 'Win rate'].iloc[0]:.1f}% · "
        f"home difference {win_delta:+.1f} percentage points. Each venue bar below totals 100%; "
        "ties/no-results and neutral or ambiguous-venue matches are excluded."
    )

    split = summary.melt(
        id_vars=["Site", "Games", "Decided"],
        value_vars=["Win %", "Loss %"],
        var_name="Outcome", value_name="Share",
    )
    win_chart = px.bar(
        split, x="Site", y="Share", color="Outcome", barmode="stack",
        text="Share",
        color_discrete_map={"Win %": PALETTE["green"], "Loss %": "#d8a19a"},
        custom_data=["Games", "Decided"],
        title="Home and away results · share of decided matches",
        labels={"Share": "Share of decided matches (%)", "Site": "Venue type"},
    )
    win_chart.update_traces(
        texttemplate="%{y:.1f}%", textposition="inside",
        hovertemplate="%{x} · %{fullData.name}<br>Share: %{y:.1f}%<br>Matches played: %{customdata[0]}<br>Decided matches: %{customdata[1]}<extra></extra>",
    )
    win_chart.update_layout(barnorm="percent", yaxis={"range": [0, 100], "ticksuffix": "%"})
    st.plotly_chart(plotly_style(win_chart, 330), width="stretch")


def ranked_bar(frame, name_column, value_column, title, color, hover_data=None, limit=10):
    ranked = frame.nlargest(limit, value_column).sort_values(value_column)
    if ranked.empty:
        st.info("No data for this selection.")
        return
    figure = px.bar(
        ranked,
        x=value_column,
        y=name_column,
        orientation="h",
        color=value_column,
        color_continuous_scale=["#dce9df", color],
        hover_data=hover_data,
        title=title,
    )
    figure.update_layout(coloraxis_showscale=False, yaxis_title=None, xaxis_title=value_column)
    st.plotly_chart(plotly_style(figure, max(300, 34 * len(ranked))), width="stretch")


def batter_bowler_matchup_charts(matchups, batter):
    matchups = matchups[matchups["Batter"].eq(batter)]
    by_bowler = matchups.groupby("Bowler", observed=True).agg(
        Runs=("Runs", "sum"), BallsFaced=("BallsFaced", "sum"),
        Dismissals=("Dismissals", "sum"),
    ).reset_index()
    by_bowler = by_bowler[by_bowler["BallsFaced"].ge(30)].copy()
    if by_bowler.empty:
        st.info("No bowler matchups have at least 30 balls faced in this dataset.")
        return

    by_bowler["Strike Rate"] = by_bowler["Runs"].mul(100).div(by_bowler["BallsFaced"])
    by_bowler["Average"] = by_bowler["Runs"].div(by_bowler["Dismissals"].replace(0, pd.NA))
    limit = st.selectbox(
        "Number of bowlers to show",
        [5, 10],
        format_func=lambda count: f"Top / bottom {count}",
        key=f"matchup-count-{batter}",
    )
    best = by_bowler.nlargest(limit, "Strike Rate").sort_values("Strike Rate")
    struggled = by_bowler.nsmallest(limit, "Strike Rate").sort_values("Strike Rate", ascending=False)

    left, right = st.columns(2)
    for column, data, heading, color in [
        (left, best, f"Highest strike rate vs bowlers · top {limit}", PALETTE["green"]),
        (right, struggled, f"Lowest strike rate vs bowlers · bottom {limit}", PALETTE["orange"]),
    ]:
        with column:
            figure = px.bar(
                data, x="Strike Rate", y="Bowler", orientation="h",
                color_discrete_sequence=[color],
                custom_data=["Runs", "BallsFaced", "Dismissals", "Average"],
                labels={"Strike Rate": "Runs per 100 balls", "Bowler": "Bowler"},
                title=heading,
            )
            figure.update_traces(
                hovertemplate=(
                    "%{y}<br>Strike rate: %{x:.1f}<br>Runs: %{customdata[0]:.0f}"
                    "<br>Balls faced: %{customdata[1]:.0f}<br>Dismissals: %{customdata[2]:.0f}"
                    "<br>Average: %{customdata[3]:.1f}<extra></extra>"
                )
            )
            figure.update_layout(showlegend=False, yaxis_title=None)
            st.plotly_chart(plotly_style(figure, max(300, 36 * len(data))), width="stretch")
    st.caption("Matchups are ranked by strike rate. Only bowlers faced for at least 30 balls are included; hover for runs, dismissals, and batting average.")


def add_bowling_contribution_index(frame, group_by=None):
    result = frame.copy()
    result["Economy"] = result["RunsConceded"].mul(6).div(result["Balls"].replace(0, pd.NA))
    result["Wickets per 100 balls"] = result["Wickets"].mul(100).div(result["Balls"].replace(0, pd.NA))
    result = result.dropna(subset=["Economy", "Wickets per 100 balls"]).copy()
    if result.empty:
        result["BCI"] = pd.Series(dtype="float64")
        return result

    if group_by:
        groups = result.groupby(group_by, observed=True)
        result["Wicket score"] = groups["Wickets per 100 balls"].rank(pct=True).mul(100)
        result["Economy score"] = groups["Economy"].rank(ascending=False, pct=True).mul(100)
    else:
        result["Wicket score"] = result["Wickets per 100 balls"].rank(pct=True).mul(100)
        result["Economy score"] = result["Economy"].rank(ascending=False, pct=True).mul(100)
    result["BCI"] = (result["Wicket score"] + result["Economy score"]) / 2
    return result


def bowler_batter_matchup_charts(matchups, bowler):
    data = matchups[matchups["Bowler"].eq(bowler)].copy()
    data = data[data["Balls"].ge(30)].copy()
    data = add_bowling_contribution_index(data)
    if data.empty:
        st.info("No batsman matchup has at least 30 legal balls for this bowler.")
        return

    limit = st.selectbox(
        "Number of batsmen to show", [5, 10],
        format_func=lambda value: f"Top / bottom {value}",
        key=f"bowler-batter-count-{bowler}",
    )
    best = data.nlargest(limit, "BCI").sort_values("BCI")
    struggled = data.nsmallest(limit, "BCI").sort_values("BCI", ascending=False)
    left, right = st.columns(2)
    for column, subset, title, color in [
        (left, best, f"Best matchups · top {limit}", PALETTE["green"]),
        (right, struggled, f"Most difficult matchups · bottom {limit}", PALETTE["orange"]),
    ]:
        with column:
            figure = px.bar(
                subset, x="BCI", y="Batter", orientation="h",
                color_discrete_sequence=[color],
                custom_data=["Wickets", "Balls", "RunsConceded", "Economy", "Wickets per 100 balls"],
                labels={"BCI": "Bowling Contribution Index (0–100)", "Batter": "Batter"},
                title=title,
            )
            figure.update_traces(hovertemplate=(
                "%{y}<br>BCI: %{x:.1f}<br>Wickets: %{customdata[0]:.0f}"
                "<br>Legal balls: %{customdata[1]:.0f}<br>Runs conceded: %{customdata[2]:.0f}"
                "<br>Economy: %{customdata[3]:.2f}<br>Wickets/100 balls: %{customdata[4]:.2f}<extra></extra>"
            ))
            figure.update_layout(showlegend=False, yaxis_title=None, xaxis={"range": [0, 100]})
            st.plotly_chart(plotly_style(figure, max(300, len(subset) * 36)), width="stretch")
    st.caption("Ranked by BCI, the average of wicket-rate percentile and inverse-economy percentile within this bowler's eligible batter matchups. Only matchups with 30+ legal balls are included.")


def bowler_venue_chart(venue_stats, bowler):
    data = venue_stats[venue_stats["Bowler"].eq(bowler)].copy()
    data = data[data["Balls"].ge(50) & data["Matches"].ge(3)].copy()
    data = add_bowling_contribution_index(data)
    if data.empty:
        st.info("No venue has at least 3 matches and 50 legal balls for this bowler.")
        return

    data = data.sort_values("BCI")
    data["Venue sample"] = data["Venue"].astype(str) + " · " + data["Matches"].astype(int).astype(str) + " matches"
    figure = px.bar(
        data, x="BCI", y="Venue sample", orientation="h",
        color="BCI", color_continuous_scale=["#d9a39a", "#e4d18c", PALETTE["green"]],
        custom_data=["Venue", "Matches", "Balls", "Wickets", "RunsConceded", "Economy", "Wickets per 100 balls"],
        labels={"BCI": "Bowling Contribution Index (0–100)", "Venue sample": "Venue · sample size"},
        title=f"{bowler} · bowling contribution by venue · all seasons",
    )
    figure.update_traces(hovertemplate=(
        "%{customdata[0]}<br>BCI: %{x:.1f}<br>Matches: %{customdata[1]:.0f}"
        "<br>Legal balls: %{customdata[2]:.0f}<br>Wickets: %{customdata[3]:.0f}"
        "<br>Runs conceded: %{customdata[4]:.0f}<br>Economy: %{customdata[5]:.2f}"
        "<br>Wickets/100 balls: %{customdata[6]:.2f}<extra></extra>"
    ))
    figure.update_layout(coloraxis_showscale=False, yaxis_title=None, xaxis={"range": [0, 100]})
    st.plotly_chart(plotly_style(figure, max(320, len(data) * 30)), width="stretch")
    st.caption("BCI is ranked within this bowler's venues. Only venues with at least 3 matches and 50 legal balls are shown.")


def bowling_performance_charts(bowler, phase_stats, batter_stats, venue_stats):
    st.subheader("Bowling contribution by phase")
    phase_data = phase_stats[phase_stats["Bowler"].eq(bowler)].copy()
    all_phase_scores = add_bowling_contribution_index(phase_stats, group_by="Phase")
    phase_data = all_phase_scores[
        all_phase_scores["Bowler"].eq(bowler) & all_phase_scores["Balls"].ge(30)
    ].copy()
    if phase_data.empty:
        st.info("No phase has at least 30 legal balls for this bowler.")
    else:
        phase_order = ["Powerplay", "Middle overs", "Death overs"]
        phase_data["Phase"] = pd.Categorical(phase_data["Phase"], phase_order, ordered=True)
        phase_data = phase_data.sort_values("Phase")
        figure = px.line(
            phase_data, x="Phase", y="BCI", markers=True,
            category_orders={"Phase": phase_order},
            color_discrete_sequence=[PALETTE["green"]],
            custom_data=["Wickets", "Balls", "RunsConceded", "Economy", "Wickets per 100 balls"],
            labels={"Phase": "Innings phase", "BCI": "Bowling Contribution Index (0–100)"},
            title=f"{bowler} · contribution by innings phase",
        )
        figure.update_traces(
            line={"width": 3}, marker={"size": 10},
            hovertemplate=(
                "%{x}<br>BCI: %{y:.1f}<br>Wickets: %{customdata[0]:.0f}"
                "<br>Legal balls: %{customdata[1]:.0f}<br>Runs conceded: %{customdata[2]:.0f}"
                "<br>Economy: %{customdata[3]:.2f}<br>Wickets/100 balls: %{customdata[4]:.2f}<extra></extra>"
            ),
        )
        figure.update_layout(yaxis={"range": [0, 100]})
        st.plotly_chart(plotly_style(figure, 360), width="stretch")
        st.caption("BCI is the average of the bowler's phase-wise percentile for wickets per 100 legal balls and inverse economy, compared with all bowlers in that phase. Higher is better.")

    st.subheader("Performance against batsmen")
    bowler_batter_matchup_charts(batter_stats, bowler)
    st.subheader("Bowling contribution by venue")
    bowler_venue_chart(venue_stats, bowler)


def batter_venue_strike_rate_chart(venue_stats, batter):
    venue_stats = venue_stats[venue_stats["Batter"].eq(batter)].copy()
    venue_stats = venue_stats[
        venue_stats["BallsFaced"].ge(50) & venue_stats["Matches"].ge(3)
    ].copy()
    if venue_stats.empty:
        st.info("No venue has at least 3 matches and 50 recorded balls faced for this batter.")
        return

    venue_stats["Strike Rate"] = venue_stats["Runs"].mul(100).div(venue_stats["BallsFaced"])
    venue_stats = venue_stats.sort_values("Strike Rate")
    venue_stats["Venue sample"] = venue_stats["Venue"].astype(str) + " · " + venue_stats["Matches"].astype(int).astype(str) + " matches"
    figure = px.bar(
        venue_stats,
        x="Strike Rate",
        y="Venue sample",
        orientation="h",
        color="Strike Rate",
        color_continuous_scale=["#8bb8a2", "#d5a34d", "#d86645"],
        custom_data=["Runs", "BallsFaced", "Innings", "Matches", "Seasons", "Venue"],
        labels={"Strike Rate": "Runs per 100 balls", "Venue sample": "Venue · sample size"},
        title=f"{batter} · strike rate by venue · all seasons",
    )
    figure.update_traces(
        hovertemplate=(
            "%{customdata[5]}<br>Strike rate: %{x:.1f}<br>Runs: %{customdata[0]:.0f}"
            "<br>Balls faced: %{customdata[1]:.0f}<br>Innings: %{customdata[2]:.0f}"
            "<br>Matches: %{customdata[3]:.0f}<br>Seasons: %{customdata[4]:.0f}<extra></extra>"
        )
    )
    figure.update_layout(coloraxis_showscale=False, yaxis_title=None)
    st.plotly_chart(plotly_style(figure, max(320, 30 * len(venue_stats))), width="stretch")
    st.caption("Each bar combines all seasons at that venue. Strike rate is runs per 100 balls; labels show the match sample. Venues with fewer than 3 matches or 50 balls faced are excluded. Pitch type is omitted because it is not recorded in the CSV and can vary by match.")


def batter_phase_contribution_chart(player_phase, team_phase_runs, batter):
    player_rows = player_phase[player_phase["Batter"].eq(batter)].copy()
    if player_rows.empty:
        st.info("No phase-by-phase batting data is available for this batter.")
        return

    team_seasons = player_rows[["Batting Team", "Year"]].drop_duplicates()
    season_totals = team_phase_runs.merge(team_seasons, on=["Batting Team", "Year"], how="inner")
    player_rows = season_totals.merge(
        player_rows,
        on=["Batting Team", "Year", "Phase"],
        how="left",
    )
    player_rows["PlayerRuns"] = player_rows["PlayerRuns"].fillna(0)
    player_rows["Contribution %"] = player_rows["PlayerRuns"].mul(100).div(
        player_rows["TeamRuns"].replace(0, pd.NA)
    ).fillna(0)
    phase_order = ["Powerplay", "Middle overs", "Death overs"]
    player_rows["Phase"] = pd.Categorical(player_rows["Phase"], phase_order, ordered=True)
    player_rows = player_rows.sort_values(["Year", "Batting Team", "Phase"])
    player_rows["Season series"] = player_rows["Year"].astype(str) + " · " + player_rows["Batting Team"].astype(str)

    figure = px.line(
        player_rows,
        x="Phase",
        y="Contribution %",
        color="Season series",
        line_group="Season series",
        markers=True,
        category_orders={"Phase": phase_order},
        color_discrete_sequence=px.colors.qualitative.Dark24,
        custom_data=["Year", "Batting Team", "PlayerRuns", "TeamRuns"],
        labels={"Phase": "Innings phase", "Contribution %": "Share of team batter runs (%)", "Season series": "Season · team"},
        title=f"{batter} · share of team runs by innings phase",
    )
    figure.update_traces(
        line={"width": 2.5},
        marker={"size": 7},
        hovertemplate=(
            "%{customdata[0]} · %{customdata[1]}<br>%{x}<br>"
            "Player runs: %{customdata[2]:.0f}<br>Team runs: %{customdata[3]:.0f}<br>"
            "Team run share: %{y:.1f}%<extra></extra>"
        ),
    )
    figure.update_layout(
        yaxis={"range": [0, 100], "ticksuffix": "%"},
        legend={"title": "Season · team"},
    )
    st.plotly_chart(plotly_style(figure, 420), width="stretch")
    st.caption("Each line is one season and batting team. The percentage is this batter's runs divided by the team's batter runs in that phase.")


def display_profile_badge(name, team=None):
    portrait = f"https://api.dicebear.com/9.x/notionists/svg?seed={quote(name)}"
    meta = f"{team} · IPL PLAYER" if team else "IPL PLAYER · PLAYER PROFILE"
    st.markdown(
        f'<div class="profile-card"><div class="profile-avatar"><img src="{portrait}" alt="Illustrated portrait for {name}"></div>'
        f'<div><h2 style="margin:0 0 .25rem">{name}</h2><div class="profile-meta">{meta}</div></div></div>',
        unsafe_allow_html=True,
    )


def display_team_badge(team):
    short, background, foreground = TEAM_BRANDS.get(team, ("IPL", "#347762", "#ffffff"))
    local_logo_name = TEAM_LOCAL_LOGOS.get(team)
    local_logo_path = TEAM_LOGO_DIR / local_logo_name if local_logo_name else None
    logo_code = TEAM_LOGO_CODES.get(team)
    if local_logo_path and local_logo_path.is_file():
        logo_data = base64.b64encode(local_logo_path.read_bytes()).decode("ascii")
        mime_type = mimetypes.guess_type(local_logo_path.name)[0] or "image/png"
        emblem = f'<img src="data:{mime_type};base64,{logo_data}" alt="{team} logo">'
        emblem_class = "team-emblem has-logo"
    elif logo_code:
        emblem = f'<img src="https://documents.iplt20.com/ipl/{logo_code}/Logos/Logooutline/{logo_code}outline.png" alt="{team} logo">'
        emblem_class = "team-emblem has-logo"
    else:
        emblem = short
        emblem_class = "team-emblem"
    st.markdown(
        f'<div class="profile-card"><div class="{emblem_class}" style="background:{background};color:{foreground}">{emblem}</div>'
        f'<div><h2 style="margin:0 0 .25rem">{team}</h2><div class="profile-meta">IPL FRANCHISE · TEAM PROFILE</div></div></div>',
        unsafe_allow_html=True,
    )


def batting_metrics(row):
    avg = row["Runs"] / row["Outs"] if row["Outs"] else row["Runs"]
    strike = 100 * row["Runs"] / row["Balls"] if row["Balls"] else 0
    return avg, strike


def bowling_metrics(row):
    economy = 6 * row["RunsConceded"] / row["Balls"] if row["Balls"] else 0
    average = row["RunsConceded"] / row["Wickets"] if row["Wickets"] else 0
    strike = row["Balls"] / row["Wickets"] if row["Wickets"] else 0
    return economy, average, strike


def overall_yearly(batting, bowling, matches, innings_scores, phase_batting, phase_bowling, outcomes, yearly_team_extras, year):
    bat = batting[batting["Year"].eq(year)]
    bowl = bowling[bowling["Year"].eq(year)]
    games = matches[matches["Year"].eq(year)]
    first_innings = innings_scores[innings_scores["Year"].eq(year) & innings_scores["Innings"].eq(1)]
    average_first = first_innings["Score"].mean() if not first_innings.empty else 0
    selected_bat_phase = phase_batting[phase_batting["Year"].eq(year)].copy()
    selected_bowl_phase = phase_bowling[phase_bowling["Year"].eq(year)].copy()
    selected_outcomes = outcomes[outcomes["Year"].eq(year)].copy()
    st.caption(f"{games['Match ID'].nunique():,} matches · average first-innings total {average_first:,.0f}")
    st.subheader("Team batting comparison by innings phase")
    selected_bat_phase["Sixes per 100 balls"] = selected_bat_phase["Sixes"].mul(100).div(
        selected_bat_phase["Balls"].replace(0, pd.NA)
    ).fillna(0)
    phase_order = ["Powerplay", "Middle overs", "Death overs"]
    team_phase_chart = selected_bat_phase.copy()
    team_phase_chart["Phase"] = pd.Categorical(team_phase_chart["Phase"], phase_order, ordered=True)
    team_phase_chart = team_phase_chart.sort_values("Phase")

    rate_chart = px.line(
        team_phase_chart, x="Phase", y="Run rate", color="Batting Team", markers=True,
        category_orders={"Phase": phase_order}, color_discrete_map=TEAM_PHASE_COLORS,
        hover_data={"Balls": True, "Runs": True, "Sixes per 100 balls": ":.1f"},
        labels={"Run rate": "Runs per over", "Phase": "Innings phase", "Batting Team": "Team"},
        title="Scoring rate by team and phase",
    )
    rate_chart.update_traces(line={"width": 2.8}, marker={"size": 8, "line": {"width": 1, "color": "#f2f5f1"}})
    st.plotly_chart(plotly_style(rate_chart, 460), width="stretch")

    sixes_chart = px.line(
        team_phase_chart, x="Phase", y="Sixes", color="Batting Team", markers=True,
        category_orders={"Phase": phase_order}, color_discrete_map=TEAM_PHASE_COLORS,
        hover_data={"Balls": True, "Sixes per 100 balls": ":.1f"},
        labels={"Sixes": "Sixes hit", "Phase": "Innings phase", "Batting Team": "Team"},
        title="Sixes hit by team and phase",
    )
    sixes_chart.update_traces(line={"width": 2.8}, marker={"size": 8, "line": {"width": 1, "color": "#f2f5f1"}})
    st.plotly_chart(plotly_style(sixes_chart, 460), width="stretch")
    st.caption("Sixes are shown as totals; hover for legal-ball counts and sixes per 100 balls to compare teams with different phase exposure.")

    st.subheader("Runs conceded by innings phase")
    economy_phase_chart = selected_bowl_phase.copy()
    economy_phase_chart["Economy"] = economy_phase_chart["RunsConceded"].mul(6).div(
        economy_phase_chart["Balls"].replace(0, pd.NA)
    ).fillna(0)
    economy_phase_chart["Phase"] = pd.Categorical(economy_phase_chart["Phase"], phase_order, ordered=True)
    economy_phase_chart = economy_phase_chart.sort_values("Phase")
    chart = px.line(
        economy_phase_chart, x="Phase", y="Economy", color="Bowling Team", markers=True,
        category_orders={"Phase": phase_order}, color_discrete_map=TEAM_PHASE_COLORS,
        hover_data={"Balls": True, "RunsConceded": True},
        labels={"Economy": "Runs conceded per over", "Phase": "Innings phase", "Bowling Team": "Team"},
        title="Runs conceded by team and phase",
    )
    chart.update_traces(line={"width": 2.8}, marker={"size": 8, "line": {"width": 1, "color": "#f2f5f1"}})
    st.plotly_chart(plotly_style(chart, 460), width="stretch")

    st.subheader("Home-team win rate by venue")
    venue_matches = games.dropna(subset=["Home Team", "Away Team"]).copy()
    venue_matches["Decided"] = venue_matches["Winner"].isin(venue_matches["Home Team"]) | venue_matches["Winner"].isin(venue_matches["Away Team"])
    venue_matches = venue_matches[venue_matches["Decided"]]
    if venue_matches.empty:
        st.info(f"No classifiable home-team results for {year}.")
    else:
        venue_summary = venue_matches.groupby("Venue", observed=True).agg(
            Matches=("Match ID", "nunique"),
            HomeWins=("Winner", lambda winners: winners.eq(venue_matches.loc[winners.index, "Home Team"]).sum()),
        ).reset_index()
        venue_summary["Home win rate"] = venue_summary["HomeWins"].mul(100).div(venue_summary["Matches"])
        venue_summary = venue_summary.sort_values("Home win rate")
        venue_chart = px.bar(
            venue_summary, x="Home win rate", y="Venue", orientation="h",
            color="Home win rate", color_continuous_scale=["#e5aa9f", "#e8d58c", PALETTE["green"]],
            custom_data=["HomeWins", "Matches"],
            labels={"Home win rate": "Designated home-team win rate (%)"},
            title=f"{year} · Designated home-team win rate by venue",
        )
        venue_chart.update_traces(
            hovertemplate="%{y}<br>Home-team win rate: %{x:.1f}%<br>Home wins: %{customdata[0]}<br>Decided matches: %{customdata[1]}<extra></extra>"
        )
        venue_chart.update_layout(coloraxis_showscale=False, xaxis={"range": [0, 100], "ticksuffix": "%"}, yaxis_title=None)
        st.plotly_chart(plotly_style(venue_chart, max(320, 28 * len(venue_summary))), width="stretch")
        st.caption("Uses only venues with an unambiguous designated home team; bars show home wins divided by decided matches at that venue.")

    st.subheader("Extras and no-balls by team")
    extras_data = yearly_team_extras[yearly_team_extras["Year"].eq(year)].copy()
    if extras_data.empty:
        st.info(f"No extras data available for {year}.")
    else:
        extras_long = extras_data.melt(
            id_vars=["Bowling Team"],
            value_vars=["ExtrasRuns", "NoBalls"],
            var_name="Measure",
            value_name="Count",
        )
        extras_long["Measure"] = extras_long["Measure"].map({
            "ExtrasRuns": "Extras conceded (runs)",
            "NoBalls": "No-ball deliveries",
        })
        extras_long["Bowling Team"] = extras_long["Bowling Team"].astype(str)
        extras_chart = px.bar(
            extras_long,
            x="Count",
            y="Bowling Team",
            color="Measure",
            facet_col="Measure",
            facet_col_spacing=0.12,
            color_discrete_map={
                "Extras conceded (runs)": "#D86645",
                "No-ball deliveries": "#287C78",
            },
            orientation="h",
            category_orders={"Bowling Team": extras_data.sort_values("ExtrasRuns")["Bowling Team"].astype(str).tolist()},
            labels={"Count": "Total", "Bowling Team": "Bowling team"},
            title=f"{year} · Extras conceded and no-ball deliveries",
        )
        for annotation in extras_chart.layout.annotations:
            annotation.text = annotation.text.replace("Measure=", "Measures ")
        extras_chart.update_xaxes(matches=None, showgrid=True, gridcolor="#e5eae5")
        extras_chart.update_yaxes(title=None)
        extras_chart.update_layout(showlegend=False)
        st.plotly_chart(plotly_style(extras_chart, max(400, 30 * len(extras_data))), width="stretch")
        st.caption("Extras are total extra runs recorded against the bowling side; no-balls are no-ball deliveries. Each panel has its own count scale.")

def player_page(
    batting, bowling, role, player, batter_bowler_matchups, batter_phase,
    team_phase_batter_runs, batter_venue, bowler_phase_career,
    bowler_batter, bowler_venue,
):
    bat = batting[batting["Batter"].eq(player)].copy()
    bowl = bowling[bowling["Bowler"].eq(player)].copy()
    team_counts = pd.concat([
        bat.groupby("Batting Team").size().rename("count").rename_axis("Team"),
        bowl.groupby("Bowling Team").size().rename("count").rename_axis("Team"),
    ]).groupby(level=0).sum() if not bat.empty or not bowl.empty else pd.Series(dtype="int64")
    main_team = str(team_counts.idxmax()) if not team_counts.empty else None
    display_profile_badge(player, main_team)
    st.write("")

    if role in {"Batsmen", "All-rounders"} and not bat.empty:
        if role == "All-rounders":
            st.subheader("Batting performance")
        st.subheader("Phase-wise contribution to team scoring")
        batter_phase_contribution_chart(batter_phase, team_phase_batter_runs, player)

        st.subheader("Performance against bowlers")
        batter_bowler_matchup_charts(batter_bowler_matchups, player)

        st.subheader("Strike rate by venue")
        batter_venue_strike_rate_chart(batter_venue, player)

        total = {
            "Runs": bat["Runs"].sum(), "Balls": bat["Balls"].sum(), "Fours": bat["Fours"].sum(),
            "Sixes": bat["Sixes"].sum(), "Dots": bat["Dots"].sum(), "Outs": bat["Outs"].sum(),
            "NotOuts": bat["NotOuts"].sum(), "Ducks": bat["Ducks"].sum(),
            "ThirtyPlus": bat["ThirtyPlus"].sum(), "Fifties": bat["Fifties"].sum(), "Hundreds": bat["Hundreds"].sum(),
            "HighScore": bat["Runs"].max(),
        }
        average, strike = batting_metrics(total)
        st.subheader("Batting card")
        st.caption(
            f"{total['Runs']:,} runs · high score {total['HighScore']:,} · average {average:.2f} · "
            f"strike rate {strike:.2f} · {total['Fours']:,} fours · {total['Sixes']:,} sixes · "
            f"{total['Fifties']:,} fifties · {total['Hundreds']:,} hundreds · {total['Dots']:,} dot balls"
        )
        bat_year = batting_seasons(bat, "Batter")
        bat_metrics = ["Runs", "Average", "Strike Rate", "HighScore", "Fours", "Sixes", "NotOuts", "Hundreds", "Fifties", "ThirtyPlus", "Dots", "Ducks"]
        bat_labels = ["Runs", "Average", "Strike rate", "High score", "Fours", "Sixes", "Not out", "100+", "50–99", "30–49", "Dot balls", "Ducks"]
        st.plotly_chart(annotated_heatmap(
            bat_year["Year"].tolist(), bat_labels, bat_year[bat_metrics].to_numpy().T,
            "Batting profile by season", normalize="row", height=390,
        ), width="stretch")

    if role in {"Bowlers", "All-rounders"} and not bowl.empty:
        st.subheader("Bowling performance")
        total_bowl = {column: bowl[column].sum() for column in ["RunsConceded", "Balls", "Wickets", "Dots", "Maidens", "FoursConceded", "SixesConceded", "FourWicketHauls", "FiveWicketHauls"]}
        economy, average, strike = bowling_metrics(total_bowl)
        st.subheader("Bowling card")
        st.caption(
            f"{total_bowl['Wickets']:,} wickets · economy {economy:.2f} · average {average:.2f} · "
            f"strike rate {strike:.2f} · {total_bowl['Balls'] // 6}.{total_bowl['Balls'] % 6} overs · "
            f"{total_bowl['Maidens']:,} maidens · {total_bowl['Dots']:,} dot balls · "
            f"{total_bowl['FourWicketHauls']:,} four-wicket hauls · {total_bowl['FiveWicketHauls']:,} five-wicket hauls"
        )
        bowling_performance_charts(player, bowler_phase_career, bowler_batter, bowler_venue)
        bowl_year = bowling_seasons(bowl, "Bowler")
        bowl_metrics = ["Wickets", "Economy", "Maidens", "Dots", "FourWicketHauls", "FiveWicketHauls", "FoursConceded", "SixesConceded"]
        bowl_labels = ["Wickets", "Economy", "Maidens", "Dot balls", "4-wicket hauls", "5-wicket hauls", "Fours conceded", "Sixes conceded"]
        st.plotly_chart(annotated_heatmap(
            bowl_year["Year"].tolist(), bowl_labels, bowl_year[bowl_metrics].to_numpy().T,
            "Bowling profile by season", normalize="row", height=360,
        ), width="stretch")

    has_batting_view = role in {"Batsmen", "All-rounders"} and not bat.empty
    has_bowling_view = role in {"Bowlers", "All-rounders"} and not bowl.empty
    if not has_batting_view and not has_bowling_view:
        st.info("There are no recorded batting or bowling deliveries for this player in the selected role.")
    st.caption("Batting average uses batter dismissals recorded in this file. Bowling wickets exclude run-outs, retired hurt/out, and obstruction-related dismissals.")


def team_page(batting, bowling, matches, innings_scores, team, phase_batting, phase_bowling, outcomes, trajectories):
    display_team_badge(team)
    st.write("")
    home_away_comparison(matches, innings_scores, team)
    bat = batting[batting["Batting Team"].eq(team)].copy()
    bowl = bowling[bowling["Bowling Team"].eq(team)].copy()
    matches_played = matches[matches["Bat First"].replace(TEAM_ALIASES).eq(team) | matches["Bat Second"].replace(TEAM_ALIASES).eq(team)]
    match_summary = matches_played.groupby("Year", as_index=False).agg(
        Matches=("Match ID", "nunique"), Wins=("Winner", lambda series: series.eq(team).sum()),
    )
    st.caption(
        f"{int(match_summary['Matches'].sum()):,} matches across {match_summary['Year'].nunique()} seasons · "
        f"{int(match_summary['Wins'].sum()):,} wins"
    )

    batting_phase = phase_batting[phase_batting["Batting Team"].eq(team)]
    bowling_phase = phase_bowling[phase_bowling["Bowling Team"].eq(team)]

    st.subheader("Typical innings progression")
    team_trajectories = trajectories[trajectories["Batting Team"].eq(team)]
    innings_trajectory_chart(team_trajectories, f"{team} · cumulative runs by over (median and 10th–90th percentile)")

    batting_by_year = batting_phase.groupby("Year", as_index=False).agg(Runs=("Runs", "sum"), Balls=("Balls", "sum"))
    batting_by_year["Batting run rate"] = batting_by_year["Runs"].mul(6).div(batting_by_year["Balls"].replace(0, pd.NA)).fillna(0)
    bowling_by_year = bowling_phase.groupby("Year", as_index=False).agg(RunsConceded=("RunsConceded", "sum"), Balls=("Balls", "sum"), Wickets=("Wickets", "sum"))
    bowling_by_year["Bowling economy"] = bowling_by_year["RunsConceded"].mul(6).div(bowling_by_year["Balls"].replace(0, pd.NA)).fillna(0)
    rate_balance = batting_by_year[["Year", "Batting run rate"]].merge(
        bowling_by_year[["Year", "Bowling economy"]], on="Year", how="outer",
    ).sort_values("Year")
    st.subheader("Batting vs bowling rate across seasons")
    rate_chart = go.Figure()
    rate_chart.add_trace(go.Scatter(
        x=rate_balance["Year"], y=rate_balance["Batting run rate"], mode="lines+markers",
        name="Batting · runs per over", line={"color": PALETTE["green"], "width": 2.5},
    ))
    rate_chart.add_trace(go.Scatter(
        x=rate_balance["Year"], y=rate_balance["Bowling economy"], mode="lines+markers",
        name="Bowling · runs conceded per over", line={"color": PALETTE["orange"], "width": 2.5},
    ))
    rate_chart.update_layout(title=f"{team} · scoring and runs-conceded rates", xaxis_title="Season", yaxis_title="Runs per over")
    st.plotly_chart(plotly_style(rate_chart), width="stretch")

    team_color = TEAM_BRANDS.get(team, ("IPL", PALETTE["green"], "#ffffff"))[1]
    st.subheader("Batting reliance by season")
    player_dependency_chart(
        bat, "Batter", "Runs", "runs", f"{team} · share of team runs by batter", team_color,
    )

    st.subheader("Bowling reliance by season")
    player_dependency_chart(
        bowl, "Bowler", "Wickets", "wickets", f"{team} · share of bowler-credited wickets", PALETTE["orange"],
    )

def main():
    apply_style()
    st.markdown(
        '<div class="masthead"><div class="brand">BOUNDARY<span>/</span><small>IPL PERFORMANCE ATLAS</small></div>'
        '<div class="brand" style="font-size:.65rem;color:#748078;letter-spacing:.12em">2008 — 2023 · BALL-BY-BALL</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<section class="hero"><div class="kicker">THE INDIAN PREMIER LEAGUE · 2008—2023</div>'
        '<h1>Every over.<br><em>Every era.</em></h1><p>A closer look at the numbers behind the noise.</p></section>',
        unsafe_allow_html=True,
    )
    st.write("")
    if not DATA_FILE.exists():
        st.error(f"Dataset not found: {DATA_FILE.name}")
        st.stop()
    (
        batting, bowling, matches, innings_scores, phase_batting, phase_bowling,
        outcomes, trajectories, yearly_team_extras, batter_bowler_matchups,
        batter_phase, team_phase_batter_runs, batter_venue, bowler_phase_career,
        bowler_batter, bowler_venue,
    ) = load_statistics(
        str(DATA_FILE), DATA_FILE.stat().st_mtime_ns,
    )
    years = sorted(int(year) for year in batting["Year"].dropna().unique())
    teams = sorted(set(batting["Batting Team"].dropna().unique()) | set(bowling["Bowling Team"].dropna().unique()))

    year_tab, team_tab, player_tab = st.tabs(["01  Yearly statistics", "02  Team statistics", "03  Player statistics"])

    with year_tab:
        st.header("Season scorebook")
        st.markdown('<div class="section-intro">One season at a time, with batting and bowling viewed separately.</div>', unsafe_allow_html=True)
        selected_year = st.selectbox("Choose a season", years, index=len(years) - 1, key="season-select")
        overall_yearly(batting, bowling, matches, innings_scores, phase_batting, phase_bowling, outcomes, yearly_team_extras, selected_year)

    with team_tab:
        st.header("Franchise through the years")
        st.markdown('<div class="section-intro">Select a side to follow its batting and bowling record across every season.</div>', unsafe_allow_html=True)
        selected_team = st.selectbox("Choose a team", teams, key="team-select")
        team_page(batting, bowling, matches, innings_scores, selected_team, phase_batting, phase_bowling, outcomes, trajectories)

    with player_tab:
        st.header("Player scorebook")
        st.markdown('<div class="section-intro">Choose a data-based role, then open an individual player profile with career and season-by-season stats.</div>', unsafe_allow_html=True)
        role_col, player_col = st.columns([1, 2])
        with role_col:
            role = st.selectbox("Player role", ["Batsmen", "Bowlers", "All-rounders"], key="player-role")
        role_lists = classify_player_roles(batting, bowling)
        player_names = role_lists[role]["Player"].tolist()
        if not player_names:
            st.info(f"No players meet the activity criteria for {role.lower()}.")
            st.stop()
        player_col_label = {"Batsmen": "batter", "Bowlers": "bowler", "All-rounders": "all-rounder"}[role]
        with player_col:
            selected_player = st.selectbox(f"Choose a {player_col_label.lower()} · top 100 by role", player_names, key=f"player-select-{role}")
        player_page(
            batting, bowling, role, selected_player, batter_bowler_matchups,
            batter_phase, team_phase_batter_runs, batter_venue,
            bowler_phase_career, bowler_batter, bowler_venue,
        )
        with st.expander("How the leader lists work"):
            st.write("Players need at least 300 batter runs from 250 balls to qualify as a batter, or at least 10 bowler-credited wickets from 300 balls to qualify as a bowler. Players meeting both criteria are listed as all-rounders. Each role list is limited to its top 100 players, ranked by runs or wickets.")
            st.markdown('<div class="note">This CSV does not identify catchers, wicketkeepers, or run-out fielders, so individual fielding statistics cannot be calculated reliably.</div>', unsafe_allow_html=True)

    st.divider()
    st.caption("Source: supplied IPL ball-by-ball CSV · Dataset coverage: 2008–2023 · Wicket credit follows dismissal method recorded in the data.")


if __name__ == "__main__":
    main()