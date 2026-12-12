# Training Tracker System

A relational database for strength training, with a Python console app on top.
Built for the course **Database Technology** at Blekinge Institute of Technology (BTH), spring 2026.

You can log workouts set by set, and the database keeps your personal records up to date, estimates your one-rep max and summarises your training. The app's menus and output are in Swedish.

## What it does

- Manage users, exercises and training programs
- Log workouts with sets, reps, weight and rest time
- Personal records update by themselves when a set is logged (trigger)
- Estimated one-rep max with the Epley formula (stored function)
- Training summary per user (stored procedure)
- Statistics: training volume per muscle group, progression per exercise and workouts per week
- Training goals with deadlines

## Database design

Eight tables with foreign keys:

| Table | Holds |
| --- | --- |
| `users` | Name, email, age and training level |
| `exercises` | Exercise catalogue with muscle group and equipment |
| `workout_programs` | Programs that belong to a user |
| `program_exercises` | Which exercises a program has, with sets, reps and order (many-to-many) |
| `workouts` | One row per training session |
| `workout_sets` | Every set in a session |
| `user_goals` | Target weight and reps with a deadline |
| `personal_records` | Best lift per user and exercise |

| Routine | Type | What it does |
| --- | --- | --- |
| `update_personal_record` | Trigger | After each new set, creates or raises the personal record for that exercise |
| `calculate_1rm(weight, reps)` | Function | Returns `weight * (1 + reps / 30)`, for example 80 kg x 5 reps = 93.33 kg |
| `get_user_summary(user_id)` | Procedure | Number of sessions, unique exercises, total volume and average session length |

`queries.sql` has five example queries that use joins over several tables, aggregation and `GROUP BY`.
All queries in the app use parameter binding, so user input is never pasted into SQL.

## Run it

Requirements: Python 3.10 or newer and MySQL 8 or MariaDB 10.5 or newer.

```bash
# 1. Create the database, the tables and the routines
mysql -u root -p -e "CREATE DATABASE trainings_tracker CHARACTER SET utf8mb4"
mysql -u root -p --default-character-set=utf8mb4 trainings_tracker < create_tables.sql
mysql -u root -p --default-character-set=utf8mb4 trainings_tracker < trigger_and_function.sql

# 2. Install the database driver
pip install mysql-connector-python

# 3. Give the app your database password (Windows: set DB_PASSWORD=...)
export DB_PASSWORD=yourpassword

# 4. Start the app
python main.py
```

The connection is configured with the environment variables `DB_HOST`, `DB_USER`, `DB_PASSWORD` and `DB_NAME` (defaults: `localhost`, `root`, empty, `trainings_tracker`).

## Files

| File | What it holds |
| --- | --- |
| `create_tables.sql` | All tables and foreign keys |
| `trigger_and_function.sql` | The trigger, the function and the procedure |
| `queries.sql` | Five example queries |
| `db_connection.py` | Database connection |
| `main.py` | Console app with 14 menu choices |
