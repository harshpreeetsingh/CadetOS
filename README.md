# KapSync

An SSKP-inspired daily planner for prep, training, kit returns, attendance and house duties.

A Class XII Python and MySQL project inspired by residential life at Sainik School Kapurthala. Choose **Sample day** to explore Kabir’s day. He has a physics revision session due, a hockey stick to return and a mess duty that clashes with an event.

## Run a house day

Pick a date in **School day** or use the arrows. **Today** uses your computer’s calendar. A fresh date starts with everyone unmarked. Opening a date creates no attendance records.

1. In **Roll call**, mark each cadet Present, Away or Event. Select Unmarked to clear a mistake after releasing any duty.
2. In **Duty board**, enter a task, pick an available cadet and click **Add duty**. Each person and task can appear once per day.
3. Use **Change** to transfer a job or **Release** to remove it. If attendance changes after assignment, use **Resolve** to find cover.
4. Switch dates and come back. Every day has its own roll and assignments. My day shows the selected cadet’s duty for that date.

## Try the sample day

Click **Sample day** to open 15 July 2026. This shortcut never resets saved changes.

1. On **My day**, mark the hockey stick returned. The kit count drops to zero.
2. Add a 30-minute prep session for 15 July 2026 and mark it done. Completed prep increases from 20 to 50 minutes. Refresh to check that it stayed saved.
3. Switch cadets to see a separate planner. Change the school day to check deadlines. Minutes count completed sessions on the selected date. Open kit loans carry across dates.
4. Open **Duty board** and choose **Resolve**. Dev has no earlier duties. Assign him and return to his planner to see the change.
5. **Roll call** controls availability for the sample evening. **Honours** shows ten published results by house.

The sample includes two earlier evenings for rotation history.

## Start in one minute

On the Mac, double-click **Start KapSync.command** in the Desktop folder. For a downloaded copy or another computer, open a terminal in the extracted directory and run **python3 app.py** (on Windows use **py app.py**). Python 3.9+ is required. Keep the terminal open. The browser opens a local address printed in the terminal. Press Ctrl+C to stop. Opening index.html directly will not start the database.

The default mode uses Python's built-in SQLite with the tables and rows in setup.sql. It works offline. Changes persist in demo.sqlite. To replay the initial scenario, stop the app and rename demo.sqlite to an unused backup name before restarting. MySQL has a separate data store.

## MySQL practical

1. On a MySQL 8.0.16+ server, execute [setup.sql](setup.sql) once in Workbench with permission to create a database. The database keeps its original name cadetday_xii for compatibility. If you already set up the previous version with all six tables, skip setup. Do not overwrite another project.
2. Run [reports.sql](reports.sql) before changing any entries. Compare the 15 exercises with the [captured MySQL output](results.txt). Use a fresh session for the transaction exercise.
3. Install the connector with `python3 -m pip install mysql-connector-python`. Run `python3 app.py --mysql` and enter a local MySQL username and password in the terminal. The account needs SELECT on the six tables, plus INSERT, UPDATE and DELETE on muster, duty and planner. The top bar should read MySQL. On Windows substitute py for python3.
4. Resolve the clash in the browser. Rerun query 5 in Workbench. The empty result means no assigned cadet is unavailable.

## Database and viva

~~~mermaid
erDiagram
    CADET ||--o{ PLANNER : plans
    HOUSE ||--o{ CADET : includes
    HOUSE ||--o{ HONOUR : receives
    CADET ||--o{ MUSTER : attends
    MUSTER ||--o| DUTY : covers
~~~

| Table | Initial rows | What a row means |
|---|---:|---|
| planner | 7 | A prep session, training session or kit return |
| house | 7 | A house mentioned in the reports |
| cadet | 12 | A fictional member of the senior pool |
| muster | 36 | One cadet's status on one date |
| duty | 12 | One assignment on one date |
| honour | 10 | A reported award in one division |

**How does the planner calculate time?** Query 14 groups completed entries by category and sums the minutes. The dashboard also filters by school day. Kit returns always use zero minutes.

**Why keep a clash in the database?** A cadet can become unavailable after the duty list is made. The old assignment stays visible until someone covers it.

**What stops a double booking?** The duty primary key protects the date and task. A separate UNIQUE constraint protects the date and cadet. The foreign key requires a corresponding roll entry.

**Why LEFT JOIN in Q8?** Cadets with no previous duties should come first. COUNT(d.task) ignores the NULL introduced by an unmatched join. COUNT(*) would count that row.

**Why use parameters?** Python passes the values separately from the SQL statement. SQLite uses question marks and MySQL Connector uses %s.

**What does ROLLBACK do?** Q12 shows a temporary replacement and then undoes the change. The app commits confirmed changes.

**Is this rotation fair over a term?** Every assignment before the selected date counts equally. A longer trial could compare duty hours and give priority to the cadet who has waited longest.

## Sources and scope

1. [The Tribune, annual function](https://www.tribuneindia.com/news/jalandhar/kapurthala-sainik-school-annual-function-azad-motilal-house-overall-champs-561541/amp) supplies three Best House awards and the NDA award.
2. [The Tribune, inter-house race](https://www.tribuneindia.com/news/jalandhar/nalwa-tagore-patel-houses-emerge-winners-in-kapurthala-sainik-school-cross-country-race-568906) supplies three cross-country and three kit layout results.
3. [School facilities](https://www.sskapurthala.com/facilities.php) describes the residential house system.

These historical results are a partial archive. All cadet names, numbers, duties, attendance and rotation rules are fictional. This independent single-user teaching demo has no login or multi-user controls. Keep real student records out of it.
