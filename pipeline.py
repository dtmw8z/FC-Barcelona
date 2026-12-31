import pandas as pd
import numpy as np
import sqlite3

def extract(file_path, skiprows=0):
    r = pd.read_csv(file_path, skiprows=skiprows)
    return r

def transform(table, season):
    t = table[(table['HomeTeam'] == "Barcelona") | (table['AwayTeam'] == "Barcelona")].copy()
    t['Date'] = pd.to_datetime(t['Date'], format='%d/%m/%Y')
    df = t.sort_values(by='Date')

    df['ishome'] = df['HomeTeam'] == "Barcelona"
    df['venue'] = np.where(df.ishome, "home", "away")
    df['opponent'] = np.where(df.ishome, df['AwayTeam'], df['HomeTeam'])

    df['shots_for'] = np.where(df.ishome, df['HS'], df['AS'])
    df['shots_against'] = np.where(df.ishome, df['AS'], df['HS'])

    df['on_target_for'] = np.where(df.ishome, df['HST'], df['AST'])
    df['on_target_against'] = np.where(df.ishome, df['AST'], df['HST'])

    df['goals_for'] = np.where(df.ishome, df['FTHG'], df['FTAG'])
    df['goals_against'] = np.where(df.ishome, df['FTAG'], df['FTHG'])

    # Only some season files have expected goals (xG), so leave it empty when it's missing
    if 'HxG' in df.columns:
        df['xg_for'] = np.where(df.ishome, df['HxG'], df['AxG'])
    else:
        df['xg_for'] = np.nan

    conditions = [
    df['goals_for'] > df['goals_against'],
    df['goals_for'] < df['goals_against'],
    df['goals_for'] == df['goals_against']
    ]

    choices = ['W', 'L', 'D']
    df['results'] = np.select(conditions,choices, default="unknown")
    points =[3,0,1]
    df['points'] = np.select(conditions,points, default=0)
    df['season'] = season

    df['match_number'] = np.arange(1, len(df)+1)
    df['total_points'] = df['points'].cumsum()

    return df[['season','match_number','Date', 'opponent', 'venue','goals_for','goals_against','shots_for','shots_against','on_target_for','on_target_against','xg_for','results','points','total_points']]

def transform_players(table, season):
    df = table[(table['Player'] != "Squad Total") & (table['Player'] != "Opponent Total")].copy()

    df = df[['Player', 'Pos', 'Age', 'MP', 'Min', 'Gls', 'Ast']]
    df = df.rename(columns={
        'Player': 'player',
        'Pos': 'position',
        'Age': 'age',
        'MP': 'matches_played',
        'Min': 'minutes',
        'Gls': 'goals',
        'Ast': 'assists'
    })

    # Players who never played have blanks, so 0 is the right value for these columns
    numbers = ['matches_played', 'minutes', 'goals', 'assists']
    df[numbers] = df[numbers].fillna(0).astype(int)
    df['age'] = df['age'].astype(int)

    df['season'] = season
    return df

def load(table, path):
    table.to_csv(path, index= False)

def load_to_db(table, db_path, name):
    connection = None
    try:
        connection = sqlite3.connect(db_path)
        table.to_sql(name,con=connection,if_exists='replace',index=False)
        print(f"Saved {len(table)} rows to {name}")

    except sqlite3.Error as error:
        print("Database error:", error)
        raise

    finally:
        if connection is not None:
            connection.close()
            print("Database connection closed.")



def main():
    season_2526 = extract('./raw/laliga_2526.csv')
    season_2627 = extract('./raw/laliga_2627.csv')

    last_season = transform(season_2526, '2025/26')
    this_season = transform(season_2627, '2026/27')

    final_table = pd.concat([last_season, this_season], ignore_index = True)

    load(final_table, './clean/barcelona_matches.csv')
    load_to_db(final_table, './clean/barcelona.db', 'matches')
    print(len(final_table))

    players_raw = extract('./raw/players.csv', skiprows=5)
    players = transform_players(players_raw, '2025/26')
    load_to_db(players, './clean/barcelona.db', 'players')


if __name__ == "__main__":
    main()
