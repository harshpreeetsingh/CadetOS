USE cadetday_xii;
-- Choose the report date here. Run the sample first to compare results.txt.
SET @school_day = '2026-07-15';

-- 1. Senior pool with house names
SELECT cid,first_name,grade,title FROM cadet JOIN house USING(hid) ORDER BY cid;

-- 2. Class XII cadets whose names start with A
SELECT cid,first_name FROM cadet WHERE grade=12 AND first_name LIKE 'A%';

-- 3. Daily headcount
SELECT duty_day,status,COUNT(*) AS total FROM muster GROUP BY duty_day,status ORDER BY duty_day,status;

-- 4. Who is unavailable today?
SELECT first_name,status FROM muster JOIN cadet USING(cid)
WHERE duty_day=@school_day AND status IN ('Away','Event') ORDER BY cid;

-- 5. Duty clashes
SELECT task,first_name,status FROM duty JOIN muster USING(duty_day,cid)
JOIN cadet USING(cid) WHERE status <> 'Present' ORDER BY task;

-- 6. Count every cadet, including those with no assignments
SELECT cid,first_name,COUNT(task) AS turns FROM cadet LEFT JOIN duty USING(cid)
GROUP BY cid,first_name ORDER BY turns,cid;

-- 7. Who has served more than once?
SELECT cid,COUNT(*) AS turns FROM duty GROUP BY cid HAVING COUNT(*)>1 ORDER BY cid;

-- 8. Available replacements with fewest previous duties first
SELECT c.cid,first_name,COUNT(d.task) AS previous_turns
FROM cadet c JOIN muster m ON c.cid=m.cid
LEFT JOIN duty d ON c.cid=d.cid AND d.duty_day<m.duty_day
WHERE m.duty_day=@school_day AND m.status='Present'
AND c.cid NOT IN (SELECT cid FROM duty WHERE duty_day=@school_day)
GROUP BY c.cid,first_name ORDER BY previous_turns,c.cid;

-- 9. House winners by category
SELECT award,honour.division,title FROM honour JOIN house USING(hid) ORDER BY award,honour.division;

-- 10. Multiple mentions across the two reports
SELECT title,COUNT(*) AS mentions FROM honour JOIN house USING(hid)
GROUP BY title HAVING COUNT(*)>=2 ORDER BY title;

-- 11. How many assignments per day?
SELECT duty_day,COUNT(*) AS jobs FROM duty GROUP BY duty_day ORDER BY duty_day;

-- 12. Try a correction without saving it
START TRANSACTION;
-- This rollback example uses only the original sample day.
UPDATE duty SET cid=109 WHERE cid=101 AND duty_day='2026-07-15' AND task='Mess register';
SELECT task,first_name FROM duty JOIN cadet USING(cid) WHERE duty_day='2026-07-15' ORDER BY task;
ROLLBACK;

-- 13. Overdue equipment
SELECT first_name,details,due_day FROM planner JOIN cadet USING(cid)
WHERE category='Kit' AND done=0 AND due_day<@school_day;

-- 14. Time spent on completed sessions
SELECT category,SUM(minutes) AS logged_minutes FROM planner
WHERE cid=101 AND done=1 GROUP BY category ORDER BY category;

-- 15. Open work in date order
SELECT due_day,details FROM planner WHERE cid=101 AND done=0 ORDER BY due_day,entry_id;
