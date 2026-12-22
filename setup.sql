CREATE DATABASE cadetday_xii;
USE cadetday_xii;

CREATE TABLE house (
  hid INT PRIMARY KEY,
  title VARCHAR(30) NOT NULL UNIQUE,
  division VARCHAR(15) NOT NULL
);

CREATE TABLE cadet (
  cid INT PRIMARY KEY,
  first_name VARCHAR(25) NOT NULL,
  grade INT NOT NULL CHECK (grade BETWEEN 6 AND 12),
  hid INT NOT NULL,
  FOREIGN KEY (hid) REFERENCES house(hid)
);

CREATE TABLE muster (
  duty_day DATE,
  cid INT,
  status VARCHAR(12) NOT NULL CHECK (status IN ('Present','Away','Event')),
  PRIMARY KEY (duty_day,cid),
  FOREIGN KEY (cid) REFERENCES cadet(cid)
);

CREATE TABLE duty (
  duty_day DATE,
  task VARCHAR(35),
  cid INT NOT NULL,
  PRIMARY KEY (duty_day,task),
  UNIQUE (duty_day,cid),
  FOREIGN KEY (duty_day,cid) REFERENCES muster(duty_day,cid)
);

CREATE TABLE honour (
  award VARCHAR(40),
  division VARCHAR(15),
  hid INT NOT NULL,
  report_id INT NOT NULL,
  PRIMARY KEY (award,division,report_id),
  FOREIGN KEY (hid) REFERENCES house(hid)
);

-- Published house results. Report numbers refer to the README.
INSERT INTO house VALUES
(1,'Azad','Senior'),(2,'Patel','Senior'),(3,'Tilak','Senior'),
(4,'Motilal','Junior'),(5,'Tagore','Junior'),(6,'Nalwa','Holding'),
(7,'Ranjit','Holding');
INSERT INTO honour VALUES
('Best house','Senior',1,1),('Best house','Junior',4,1),
('Best house','Holding',6,1),('Most NDA entrants','Overall',3,1),
('9 km cross-country','Holding',6,2),('9 km cross-country','Junior',5,2),
('9 km cross-country','Senior',2,2),('Kit layout','Holding',7,2),
('Kit layout','Junior',5,2),('Kit layout','Senior',3,2);

-- Fictional senior duty pool. No school register was used.
INSERT INTO cadet VALUES
(101,'Kabir',12,1),(102,'Arjun',11,2),(103,'Fateh',12,3),
(104,'Veer',11,1),(105,'Manav',12,2),(106,'Neel',11,3),
(107,'Angad',12,1),(108,'Rohan',11,2),(109,'Dev',12,3),
(110,'Ishaan',11,1),(111,'Yuvraj',12,2),(112,'Samar',11,3);

INSERT INTO muster SELECT '2026-07-13',cid,'Present' FROM cadet;
INSERT INTO muster SELECT '2026-07-14',cid,'Present' FROM cadet;
INSERT INTO muster SELECT '2026-07-15',cid,'Present' FROM cadet;
UPDATE muster SET status='Event' WHERE duty_day='2026-07-15' AND cid IN (101,108);
UPDATE muster SET status='Away' WHERE duty_day='2026-07-15' AND cid=111;

INSERT INTO duty VALUES
('2026-07-13','Mess register',101),('2026-07-13','Library desk',102),
('2026-07-13','Sports kit',103),('2026-07-13','Prep room',104),
('2026-07-14','Mess register',105),('2026-07-14','Library desk',106),
('2026-07-14','Sports kit',107),('2026-07-14','Prep room',108),
('2026-07-15','Mess register',101),('2026-07-15','Library desk',106),
('2026-07-15','Sports kit',103),('2026-07-15','Prep room',104);

-- Personal planner. A kit entry stays open until returned.
CREATE TABLE planner (
  entry_id VARCHAR(32) PRIMARY KEY,
  cid INT NOT NULL,
  due_day DATE NOT NULL,
  category VARCHAR(12) NOT NULL CHECK (category IN ('Prep','Kit','Training')),
  details VARCHAR(80) NOT NULL,
  minutes INT NOT NULL CHECK (minutes BETWEEN 0 AND 600),
  done INT NOT NULL CHECK (done IN (0,1)),
  FOREIGN KEY (cid) REFERENCES cadet(cid)
);
INSERT INTO planner VALUES
('a',101,'2026-07-15','Prep','Physics - revise ray diagrams',35,0),
('b',101,'2026-07-15','Training','Hockey practice',50,1),
('c',101,'2026-07-14','Kit','Return hockey stick 07',0,0),
('d',101,'2026-07-16','Prep','Maths - integration worksheet',45,0),
('e',101,'2026-07-15','Prep','English - reading notes',20,1),
('f',109,'2026-07-15','Training','Cross-country practice',30,0),
('g',109,'2026-07-16','Kit','Return bib 14',0,0);
