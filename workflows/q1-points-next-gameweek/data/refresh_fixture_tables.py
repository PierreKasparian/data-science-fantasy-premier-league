"""Rebuild Q1's fixture results lookup from the team's 2017/18 data. Uses Python's standard library."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data"


def read(path):
    with path.open(encoding="utf-8-sig", errors="replace", newline="") as file:
        yield from csv.DictReader(file)


def save(name, headings, rows):
    with (HERE / name).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(headings.split())
        writer.writerows(rows)


# FPL reports each fixture once per player. Each side identifies the opposing club.
sides = {}
games = {}
for row in read(DATA / "raw/fpl/2017-18/merged_gw.csv"):
    fixture = int(row["fixture"])
    sides[fixture, row["was_home"] == "True"] = int(row["opponent_team"])
    games[fixture] = (row["kickoff_time"][:10], int(row["GW"]), int(row["team_h_score"]), int(row["team_a_score"]))

# Season-specific FPL club IDs (1–20) correspond to the following Wyscout IDs.
wyscout = dict(enumerate([1609, 1659, 1651, 1646, 1610, 1628, 1623, 1673, 1631, 1612,
                          1625, 1611, 1613, 1619, 1639, 10531, 1624, 1644, 1627, 1633], start=1))
matches = {(m["dateutc"][:10], int(m["homeTeamId"]), int(m["awayTeamId"])): m
           for m in read(DATA / "cleaned/premier-league-2017-18/matches.csv")}
dates_by_club = defaultdict(list)
cutoff = {}
results = []
for fixture, (date, week, hg, ag) in sorted(games.items(), key=lambda item: (item[1][0], item[0])):
    home, away = sides[fixture, False], sides[fixture, True]
    match = matches[date, wyscout[home], wyscout[away]]
    assert (hg, ag) == (int(match["homeScore"]), int(match["awayScore"]))
    cutoff[week] = max(date, cutoff.get(week, ""))
    for club, opponent, scored, conceded in [(home, away, hg, ag), (away, home, ag, hg)]:
        dates_by_club[club].append(date)
        results.append((fixture, club, opponent, match["matchId"], date, len(dates_by_club[club]), scored, conceded))

assert len(games) == len(matches) == 380 and len(results) == 760
save("fixture_results.csv", "fixture playing_club opponent_team matchId kickoff_date match_no goals_for goals_against", results)
