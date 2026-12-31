import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Is this season's Barcelona better than last season's?")

connection = sqlite3.connect('./clean/barcelona.db')

# How many matches have been played this season? Compare the same number from last season
played = int(pd.read_sql("SELECT MAX(match_number) AS played FROM matches WHERE season = '2026/27'", connection)['played'].iloc[0])
st.write(f"Comparing the first {played} La Liga matches of each season.")

# Each ? in a query is filled in with the number of matches played
points_race = pd.read_sql("""
    SELECT season, match_number, total_points
    FROM matches
    WHERE match_number <= ?
    ORDER BY season, match_number
""", connection, params=(played,))

goals = pd.read_sql("""
    SELECT season, SUM(goals_for) AS goals_for, SUM(goals_against) AS goals_against
    FROM matches
    WHERE match_number <= ?
    GROUP BY season
""", connection, params=(played,))

shots = pd.read_sql("""
    SELECT season, SUM(on_target_for) AS on_target_for, SUM(on_target_against) AS on_target_against
    FROM matches
    WHERE match_number <= ?
    GROUP BY season
""", connection, params=(played,))

venues = pd.read_sql("""
    SELECT season, venue, AVG(goals_for) AS goals_per_match
    FROM matches
    WHERE match_number <= ?
    GROUP BY season, venue
""", connection, params=(played,))

xg = pd.read_sql("""
    SELECT match_number, goals_for, xg_for
    FROM matches
    WHERE season = '2026/27' AND match_number <= ?
    ORDER BY match_number
""", connection, params=(played,))

scorers = pd.read_sql("""
    SELECT player, goals
    FROM players
    WHERE goals >= 3
    ORDER BY goals DESC
""", connection)

last_season = points_race[points_race['season'] == '2025/26']
this_season = points_race[points_race['season'] == '2026/27']

match_ticks = range(1, played + 1, 1 if played <= 20 else 2)

# Chart 1: points race
gap = this_season['total_points'].iloc[-1] - last_season['total_points'].iloc[-1]
if gap > 0:
    race_title = f"Barcelona are {gap} points ahead of last season's pace"
elif gap < 0:
    race_title = f"Barcelona are {-gap} points behind last season's pace"
else:
    race_title = "Barcelona are level with last season's pace"

fig, ax = plt.subplots()
ax.plot(last_season['match_number'], last_season['total_points'], label='Season 25/26', color='grey')
ax.plot(this_season['match_number'], this_season['total_points'], label='Season 26/27', color='red')

ax.set_title(race_title)
ax.set_xlabel('Match Number')
ax.set_ylabel('Total Points')
ax.set_xticks(match_ticks)
ax.legend()

st.pyplot(fig)

# Chart 2: goals scored and conceded
goals_table = goals.set_index('season').T
goals_table.index = ['Scored', 'Conceded']
change = goals_table['2026/27'] - goals_table['2025/26']

fig, ax = plt.subplots()
goals_table.plot(kind='bar', color=['grey', 'red'], rot=0, ax=ax)

for bars in ax.containers:
    ax.bar_label(bars)

ax.set_title(f"Change from last season: {change['Scored']:+d} scored, {change['Conceded']:+d} conceded")
ax.set_ylabel(f'Goals in the first {played} matches')
ax.legend(title='Season')

st.pyplot(fig)

# Chart 3: shots on target
shots_table = shots.set_index('season').T
shots_table.index = ['Barcelona', 'Opponents']
shots_change = shots_table['2026/27'] - shots_table['2025/26']

fig, ax = plt.subplots()
shots_table.plot(kind='bar', color=['grey', 'red'], rot=0, ax=ax)

for bars in ax.containers:
    ax.bar_label(bars)

ax.set_title(f"Shots on target: {shots_change['Barcelona']:+d} for Barcelona, {shots_change['Opponents']:+d} for opponents")
ax.set_ylabel(f'Shots on target in the first {played} matches')
ax.legend(title='Season')

st.pyplot(fig)

# Chart 4: goals against expected goals (xG)
xg['total_goals'] = xg['goals_for'].cumsum()
xg['total_xg'] = xg['xg_for'].cumsum()
extra = xg['total_goals'].iloc[-1] - xg['total_xg'].iloc[-1]

fig, ax = plt.subplots()
ax.plot(xg['match_number'], xg['total_xg'], label='Expected goals (xG)', color='grey')
ax.plot(xg['match_number'], xg['total_goals'], label='Goals', color='red')
ax.fill_between(xg['match_number'], xg['total_xg'], xg['total_goals'], color='red', alpha=0.2)

ax.set_title(f"Barcelona have scored {abs(extra):.1f} {'more' if extra >= 0 else 'fewer'} goals than expected")
ax.set_xlabel('Match Number')
ax.set_ylabel('Total Goals')
ax.set_xticks(match_ticks)
ax.legend()

st.pyplot(fig)

# Chart 5: home against away
venue_table = venues.pivot(index='venue', columns='season', values='goals_per_match')
venue_table = venue_table.loc[['home', 'away']]
venue_table.index = ['Home', 'Away']

fig, ax = plt.subplots()
venue_table.plot(kind='bar', color=['grey', 'red'], rot=0, ax=ax)

for bars in ax.containers:
    ax.bar_label(bars, fmt='%.1f')

ax.set_title('Goals per match, home and away')
ax.set_ylabel('Goals per match')
ax.legend(title='Season')

st.pyplot(fig)

# Chart 6: last season's top scorers, with the top 3 in red
colors = ['red'] * 3 + ['grey'] * (len(scorers) - 3)

fig, ax = plt.subplots()
bars = ax.barh(scorers['player'], scorers['goals'], color=colors)
ax.bar_label(bars)
ax.invert_yaxis()

ax.set_title('Three players scored almost half of the 2025/26 goals')
ax.set_xlabel('Goals (players with 3 or more)')

fig.tight_layout()
st.pyplot(fig)

# Table: every match in the chosen season, newest first
st.subheader("All matches")
season = st.selectbox("Choose a season", ['2026/27', '2025/26'])

match_list = pd.read_sql("""
    SELECT
        match_number AS "Match",
        DATE(Date) AS "Date",
        opponent AS "Opponent",
        venue AS "Venue",
        goals_for AS "Goals for",
        goals_against AS "Goals against",
        results AS "Result"
    FROM matches
    WHERE season = ?
    ORDER BY match_number DESC
""", connection, params=(season,))
connection.close()

st.dataframe(match_list, hide_index=True)
