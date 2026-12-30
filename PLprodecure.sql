--Procedure: RegisterStudent
--Registers a student for a course after checking whether that enrollment already exists.
CREATE OR REPLACE PROCEDURE RegisterStudent (
    p_usn         IN VARCHAR2,
    p_course_code IN VARCHAR2,
    p_marks       IN NUMBER DEFAULT NULL
) AS
    v_count NUMBER;
BEGIN
    -- 1. Check if the student is already registered for this course
    SELECT COUNT(*) INTO v_count
    FROM Registration
    WHERE USN = p_usn AND COURSECODE = p_course_code;

    -- 2. Prevent duplicate enrollment; otherwise insert
    IF v_count > 0 THEN
        DBMS_OUTPUT.PUT_LINE('Student ' || p_usn || ' is already registered for ' || p_course_code || '.');
    ELSE
        INSERT INTO Registration (USN, COURSECODE, MARKS)
        VALUES (p_usn, p_course_code, p_marks);
        COMMIT;
        DBMS_OUTPUT.PUT_LINE('Successfully registered ' || p_usn || ' for ' || p_course_code || '.');
    END IF;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('Error: ' || SQLERRM);
END;
/

--Verified Execution:
SET SERVEROUTPUT ON;
BEGIN
    RegisterStudent('1BG23CS001', 'CS103', 84);
END;
/

--Function: GetAverageMarks
CREATE OR REPLACE FUNCTION GetAverageMarks (
    p_usn IN VARCHAR2
) RETURN NUMBER AS
    v_avg NUMBER(5, 2);
BEGIN
    SELECT ROUND(AVG(MARKS), 2) INTO v_avg
    FROM Registration
    WHERE USN = p_usn;

    RETURN NVL(v_avg, 0);
END;
/

--Verified Execution:
SELECT USN, STUDENTNAME, GetAverageMarks(USN) AS AVG_MARKS
FROM Student
ORDER BY USN;