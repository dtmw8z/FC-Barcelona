"""Check the database after the pipeline has run. Stops with an error if something is wrong."""
import sqlite3

import pandas as pd


def check(ok, message):
    if not ok:
        raise ValueError(f"Check failed: {message}")
    print("OK:", message)


def main():
    connection = sqlite3.connect('./clean/barcelona.db')
    matches = pd.read_sql("SELECT * FROM matches", connection)
    players = pd.read_sql("SELECT * FROM players", connection)
    connection.close()

    check(len(matches) > 0, "there are matches")
    check(not matches.duplicated(['season', 'match_number']).any(), "no match is saved twice")
    check(matches.groupby('season').size().max() <= 38, "no season has more than 38 matches")
    check(matches['results'].isin(['W', 'D', 'L']).all(), "every match has a result")
    check(matches[['goals_for', 'goals_against']].notna().all().all(), "every match has a score")

    check(len(players) > 0, "there are players")
    check(not players['player'].str.contains('Total').any(), "the total rows are removed")


if __name__ == "__main__":
    main()
