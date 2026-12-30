--A. Display Students Registered for a Specific Course
--This query retrieves the roster of students enrolled in a given course (for example, 'CS101').
SELECT s.USN,
       s.STUDENTNAME,
       s.DEPARTMENT,
       s.SEMESTER,
       c.COURSECODE,
       c.COURSENAME
FROM Student s
JOIN Registration r ON s.USN = r.USN
JOIN Course c       ON r.COURSECODE = c.COURSECODE
WHERE c.COURSECODE = 'CS101'
ORDER BY s.USN;

--Course-Wise Student Counts
--This query counts how many students are enrolled in each course, including courses that currently have zero registrations.
SELECT c.COURSECODE,
       c.COURSENAME,
       COUNT(r.USN) AS TOTAL_STUDENTS
FROM Course c
LEFT JOIN Registration r ON c.COURSECODE = r.COURSECODE
GROUP BY c.COURSECODE, c.COURSENAME
ORDER BY c.COURSECODE;

--Student Results (Marks and Dynamically Derived Grades)
--Because GRADE was removed from REGISTRATION to satisfy strict 3NF (eliminating the transitive dependency REGISTRATIONID → MARKS → GRADE), grades are computed dynamically by joining GRADESCALE.
SELECT s.USN,
       s.STUDENTNAME,
       c.COURSECODE,
       c.COURSENAME,
       r.MARKS,
       g.GRADE
FROM Student s
JOIN Registration r    ON s.USN = r.USN
JOIN Course c          ON r.COURSECODE = c.COURSECODE
LEFT JOIN GradeScale g ON r.MARKS BETWEEN g.MINMARKS AND g.MAXMARKS
ORDER BY s.USN, c.COURSECODE;