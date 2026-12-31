"""Download this season's La Liga matches. The old file is only replaced if the new one looks right."""
import io
import os
import urllib.request

import pandas as pd

URL = 'https://www.football-data.co.uk/mmz4281/2627/SP1.csv'
PATH = './raw/laliga_2627.csv'
NEEDED = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'HS', 'AS', 'HST', 'AST', 'HxG', 'AxG']


def download(url, path):
    with urllib.request.urlopen(url, timeout=30) as response:
        content = response.read()

    new = pd.read_csv(io.BytesIO(content))

    missing = [column for column in NEEDED if column not in new.columns]
    if missing:
        raise ValueError(f"The new file is missing columns: {missing}")

    old_rows = len(pd.read_csv(path)) if os.path.exists(path) else 0
    if len(new) < old_rows:
        raise ValueError(f"The new file has fewer matches ({len(new)}) than the old one ({old_rows})")

    # Save under a temporary name first, so a crash can't leave a half-written file
    temporary = path + '.tmp'
    with open(temporary, 'wb') as file:
        file.write(content)
    os.replace(temporary, path)

    print(f"Downloaded {len(new)} matches ({len(new) - old_rows} new)")


if __name__ == "__main__":
    download(URL, PATH)
