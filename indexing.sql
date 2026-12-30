--A. Index Creation and Verification
--By default, Oracle creates a unique B-Tree index on the primary key (REGISTRATIONID, named SYS_C008837 in your schema). However, queries filtering or grouping by COURSECODE cannot use that primary-key index. Creating a secondary index on COURSECODE addresses this:
--SQL
CREATE INDEX idx_reg_course ON Registration(COURSECODE);

--To confirm both indexes on REGISTRATION:SQL
SELECT index_name, table_name, column_name
FROM user_ind_columns
WHERE table_name = 'REGISTRATION';

--Checking the execution plan: You can inspect how Oracle executes a query using:SQL
EXPLAIN PLAN FOR
SELECT * FROM Registration WHERE COURSECODE = 'CS101';

SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY);