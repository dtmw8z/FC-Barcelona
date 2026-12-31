# Is this season's Barcelona better than last season's?

A small data pipeline that downloads La Liga results and compares FC Barcelona's 2026/27 season with the same number of matches from 2025/26.

**Short answer after 18 matches (21 December 2026):** yes, so far. They have 5 more points and 20 more goals. But they have also scored 12.5 more goals than their chances suggest, which is hard to keep up.

| First 18 matches | 2025/26 | 2026/27 |
|---|---|---|
| Points | 46 | 51 |
| Goals scored | 51 | 71 |
| Goals conceded | 20 | 18 |
| Shots | 358 | 369 |
| Goals per 100 shots | 14.2 | 19.2 |
| Goals per away match | 2.6 | 4.4 |

![Goals against expected goals](images/goals_vs_xg.png)

## How it works

```
download.py  ->  raw CSV files  ->  pipeline.py  ->  SQLite database  ->  dashboard.py
                                    (extract,         (matches and
                                     transform,        players tables)
                                     load)
```

| File | What it does |
|---|---|
| `download.py` | Gets this season's newest results, and keeps the old file if the new one looks wrong |
| `pipeline.py` | Reads the raw files, reshapes them to Barcelona's point of view, and saves them |
| `checks.py` | Stops with an error if the saved data looks wrong |
| `dashboard.py` | Shows six charts from the database |
| `dags/barcelona_dag.py` | Tells Airflow to download, run the pipeline, then the checks, every Monday at 08:00 UTC |
| `barcelona_2026vs2027.ipynb` | The notebook where the analysis started |

**Tools:** Python, pandas, SQLite, SQL, Streamlit, Docker and Airflow.

## Run it

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/).

**Pipeline and dashboard:**

```bash
docker compose up --build
```

Then open http://localhost:8502.

**With Airflow too:**

```bash
docker compose --profile airflow up --build
```

Then open http://localhost:8080. The username is `admin`, and this command shows the password:

```bash
docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
```

**Stop everything:**

```bash
docker compose --profile airflow down
```

**Without Docker:**

```bash
pip install -r requirements.txt
python download.py
python pipeline.py
python checks.py
streamlit run dashboard.py
```

## Good to know

- La Liga only: no Champions League or cup matches.
- The opponents were not all the same in both seasons.
- Expected goals (xG) are only available for 2026/27, so the two seasons' xG can't be compared.
- Player goals add up to 94, while the team scored 95 in the match results.
- Only the match file is downloaded. The player file is updated by hand.
- The dashboard updates itself with new matches. The results table and image in this README don't.

## Data

- Matches: [football-data.co.uk](https://www.football-data.co.uk/spainm.php)
- Players: Sports Reference ([FBref](https://fbref.com))

Built as a learning project, with Claude as teacher and coding helper.
