# CadetOS
### Evening duty register · Class XII Computer Science · Python + MySQL

Kabir is due at the mess desk, but roll call shows he is representing his house at an event. Who can cover his turn without giving someone a second job that evening?

CadetOS checks the roll, excludes everyone already assigned, and ranks the remaining cadets by previous duties. The duty in-charge makes the final choice. The exercise uses one simulated evening, 15 July 2026, with two earlier days for comparison.

## Start in one minute

On the Mac, double-click **Start CadetOS.command** in the Desktop folder. For a downloaded copy or another computer, open a terminal in the extracted directory and run **python3 app.py** (on Windows use **py app.py**). Python 3.9+ is required. Keep the terminal open. The browser opens a local address printed in the terminal. Press Ctrl+C to stop. Opening index.html directly will not start the database.

The default mode uses Python's built-in SQLite with the tables and rows in setup.sql. It works offline. Changes persist in demo.sqlite. To replay the initial scenario, stop the app and rename demo.sqlite to an unused backup name before restarting. MySQL has a separate data store.

## MySQL practical

1. On a MySQL 8.0.16+ server, execute [setup.sql](setup.sql) once in Workbench with permission to create a database. Use a fresh server or schema name if cadetos_xii exists. Do not overwrite another project.
2. Run [reports.sql](reports.sql) before changing any entries. Compare the 12 exercises with the [captured MySQL output](results.txt). Use a fresh session for the transaction exercise.
3. Install the connector with `python3 -m pip install mysql-connector-python`. Run `python3 app.py --mysql` and enter a local MySQL username and password in the terminal. The account needs SELECT on the five tables and UPDATE on muster and duty. The top bar should read MySQL. On Windows substitute py for python3.
4. Resolve the clash in the browser. Rerun query 5 in Workbench. The empty result means no assigned cadet is unavailable.

## Demonstration

- Open **Duty board**. Nine cadets are present, two are at events and one is away. Four jobs are assigned. Kabir has a clash.
- Click **Resolve**. Dev, Ishaan and Samar each have zero previous duties. Dev comes first by ID. Choose **Assign duty**, then refresh. The clash count stays at zero.
- In **Roll call**, search for Dev and change his status to Away. Return to the board. The clash reappears. Change him back to Present to clear it.
- Open **Honours** to compare the senior Best House winner with the senior cross-country winner.

## Database and viva

~~~mermaid
erDiagram
    HOUSE ||--o{ CADET : includes
    HOUSE ||--o{ HONOUR : receives
    CADET ||--o{ MUSTER : attends
    MUSTER ||--o| DUTY : covers
~~~

| Table | Initial rows | What a row means |
|---|---:|---|
| house | 7 | A house mentioned in the reports |
| cadet | 12 | A fictional member of the senior pool |
| muster | 36 | One cadet's status on one date |
| duty | 12 | One assignment on one date |
| honour | 10 | A reported award in one division |

**Why keep a clash in the database?** A cadet can become unavailable after the duty list is made. The old assignment stays visible until someone covers it.

**What stops a double booking?** The duty primary key protects the date and task. A separate UNIQUE constraint protects the date and cadet. The foreign key requires a corresponding roll entry.

**Why LEFT JOIN in Q8?** Cadets with no previous duties should come first. COUNT(d.task) ignores the NULL introduced by an unmatched join. COUNT(*) would count that row.

**Why use parameters?** Python passes the values separately from the SQL statement. SQLite uses question marks and MySQL Connector uses %s.

**What does ROLLBACK do?** Q12 shows a temporary replacement and then undoes the change. The app commits confirmed changes.

**Is this rotation fair over a term?** Only two previous dates count here. A longer trial could compare duty hours and give priority to the cadet who has waited longest.

## Sources and scope

1. [The Tribune, annual function](https://www.tribuneindia.com/news/jalandhar/kapurthala-sainik-school-annual-function-azad-motilal-house-overall-champs-561541/amp) supplies three Best House awards and the NDA award.
2. [The Tribune, inter-house race](https://www.tribuneindia.com/news/jalandhar/nalwa-tagore-patel-houses-emerge-winners-in-kapurthala-sainik-school-cross-country-race-568906) supplies three cross-country and three kit layout results.
3. [School facilities](https://www.sskapurthala.com/facilities.php) describes the residential house system.

These historical results are a partial archive. All cadet names, numbers, duties, attendance and rotation rules are fictional. This independent single-user teaching demo has no login or multi-user controls. Keep real student records out of it.
