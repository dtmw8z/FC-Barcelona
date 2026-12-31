# Is this season's Barcelona better than last season's?

A small data pipeline that compares FC Barcelona's first 18 La Liga matches of 2026/27 with the first 18 of 2025/26.

**Short answer:** yes, so far. They have 5 more points and 20 more goals. But they have also scored 12.5 more goals than their chances suggest, which is hard to keep up.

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
raw CSV files  ->  pipeline.py  ->  SQLite database  ->  dashboard.py
                   (extract,         (matches and
                    transform,        players tables)
                    load)
```

| File | What it does |
|---|---|
| `pipeline.py` | Reads the raw files, reshapes them to Barcelona's point of view, and saves them |
| `checks.py` | Stops with an error if the saved data looks wrong |
| `dashboard.py` | Shows five charts from the database |
| `dags/barcelona_dag.py` | Tells Airflow to run the pipeline, then the checks, every Monday at 08:00 UTC |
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
python pipeline.py
python checks.py
streamlit run dashboard.py
```

## Good to know

- La Liga only: no Champions League or cup matches.
- The first 18 opponents were not all the same in both seasons.
- Expected goals (xG) are only available for 2026/27, so the two seasons' xG can't be compared.
- Player goals add up to 94, while the team scored 95 in the match results.
- The pipeline reads the files in `raw/`. It doesn't download new ones, so replace them to update the data.
- The chart titles are written by hand for the first 18 matches.

## Data

- Matches: [football-data.co.uk](https://www.football-data.co.uk/spainm.php)
- Players: Sports Reference ([FBref](https://fbref.com))

Built as a learning project, with Claude as teacher and coding helper.
