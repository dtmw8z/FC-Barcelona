import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Is this season's Barcelona better than last season's?")

# Read the first 18 matches of each season from the database
connection = sqlite3.connect('./clean/barcelona.db')
first_18 = pd.read_sql("""
    SELECT season, match_number, total_points
    FROM matches
    WHERE match_number <= 18
    ORDER BY season, match_number
""", connection)

goals = pd.read_sql("""
    SELECT season, SUM(goals_for) AS goals_for, SUM(goals_against) AS goals_against
    FROM matches
    WHERE match_number <= 18
    GROUP BY season
""", connection)

venues = pd.read_sql("""
    SELECT season, venue, AVG(goals_for) AS goals_per_match
    FROM matches
    WHERE match_number <= 18
    GROUP BY season, venue
""", connection)

xg = pd.read_sql("""
    SELECT match_number, goals_for, xg_for
    FROM matches
    WHERE season = '2026/27' AND match_number <= 18
    ORDER BY match_number
""", connection)

scorers = pd.read_sql("""
    SELECT player, goals
    FROM players
    WHERE goals >= 3
    ORDER BY goals DESC
""", connection)
connection.close()

last_season = first_18[first_18['season'] == '2025/26']
this_season = first_18[first_18['season'] == '2026/27']

# Chart 1: points race
fig, ax = plt.subplots()
ax.plot(last_season['match_number'], last_season['total_points'], label='Season 25/26', color='grey')
ax.plot(this_season['match_number'], this_season['total_points'], label='Season 26/27', color='red')

ax.set_title("Barcelona are 5 points ahead of last season's pace")
ax.set_xlabel('Match Number')
ax.set_ylabel('Total Points')
ax.set_xticks(range(1, 19))
ax.legend()

st.pyplot(fig)

# Chart 2: goals scored and conceded
goals_table = goals.set_index('season').T
goals_table.index = ['Scored', 'Conceded']

fig, ax = plt.subplots()
goals_table.plot(kind='bar', color=['grey', 'red'], rot=0, ax=ax)

for bars in ax.containers:
    ax.bar_label(bars)

ax.set_title('20 more goals scored, but the defence is about the same')
ax.set_ylabel('Goals in the first 18 matches')
ax.legend(title='Season')

st.pyplot(fig)

# Chart 3: goals against expected goals (xG)
xg['total_goals'] = xg['goals_for'].cumsum()
xg['total_xg'] = xg['xg_for'].cumsum()

fig, ax = plt.subplots()
ax.plot(xg['match_number'], xg['total_xg'], label='Expected goals (xG)', color='grey')
ax.plot(xg['match_number'], xg['total_goals'], label='Goals', color='red')
ax.fill_between(xg['match_number'], xg['total_xg'], xg['total_goals'], color='red', alpha=0.2)

ax.set_title('Barcelona have scored 12.5 more goals than expected')
ax.set_xlabel('Match Number')
ax.set_ylabel('Total Goals')
ax.set_xticks(range(1, 19))
ax.legend()

st.pyplot(fig)

# Chart 4: home against away
venue_table = venues.pivot(index='venue', columns='season', values='goals_per_match')
venue_table = venue_table.loc[['home', 'away']]
venue_table.index = ['Home', 'Away']

fig, ax = plt.subplots()
venue_table.plot(kind='bar', color=['grey', 'red'], rot=0, ax=ax)

for bars in ax.containers:
    ax.bar_label(bars, fmt='%.1f')

ax.set_title('The biggest jump is away from home')
ax.set_ylabel('Goals per match')
ax.legend(title='Season')

st.pyplot(fig)

# Chart 5: last season's top scorers, with the top 3 in red
colors = ['red'] * 3 + ['grey'] * (len(scorers) - 3)

fig, ax = plt.subplots()
bars = ax.barh(scorers['player'], scorers['goals'], color=colors)
ax.bar_label(bars)
ax.invert_yaxis()

ax.set_title('Three players scored almost half of the 2025/26 goals')
ax.set_xlabel('Goals (players with 3 or more)')

fig.tight_layout()
st.pyplot(fig)
