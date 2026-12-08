CREATE DATABASE IF NOT EXISTS banking_intelligence;

USE banking_intelligence;

SELECT DATABASE();

USE banking_intelligence;

SELECT COUNT(*) AS total_records
FROM raw_credit_customers;

SELECT *
FROM raw_credit_customers
LIMIT 10;

DESCRIBE raw_credit_customers;

USE banking_intelligence;

SELECT COUNT(*) AS total_records
FROM raw_credit_customers;

SELECT *
FROM raw_credit_customers
LIMIT 5;

SELECT COUNT(*) AS total_records
FROM raw_credit_customers;

SELECT DISTINCT `ï»¿`
FROM raw_credit_customers
LIMIT 10;

SELECT COUNT(*) AS total_records
FROM raw_credit_customers;

SELECT *
FROM raw_credit_customers
WHERE X1 = 'ID';

SELECT *
FROM raw_credit_customers
WHERE `ï»¿` = 'ID';

SELECT COUNT(*) AS total_records
FROM raw_credit_customers;

USE banking_intelligence;

SHOW COLUMNS FROM raw_credit_customers;

USE banking_intelligence;

CREATE TABLE clean_credit_customers (
    ID INT,
    LIMIT_BAL DECIMAL(12,2),
    SEX INT,
    EDUCATION INT,
    MARRIAGE INT,
    AGE INT,
    PAY_0 INT,
    PAY_2 INT,
    PAY_3 INT,
    PAY_4 INT,
    PAY_5 INT,
    PAY_6 INT,
    BILL_AMT1 DECIMAL(12,2),
    BILL_AMT2 DECIMAL(12,2),
    BILL_AMT3 DECIMAL(12,2),
    BILL_AMT4 DECIMAL(12,2),
    BILL_AMT5 DECIMAL(12,2),
    BILL_AMT6 DECIMAL(12,2),
    PAY_AMT1 DECIMAL(12,2),
    PAY_AMT2 DECIMAL(12,2),
    PAY_AMT3 DECIMAL(12,2),
    PAY_AMT4 DECIMAL(12,2),
    PAY_AMT5 DECIMAL(12,2),
    PAY_AMT6 DECIMAL(12,2),
    default_payment INT
);

INSERT INTO clean_credit_customers
SELECT
    CAST(`ï»¿` AS UNSIGNED),
    CAST(X1 AS DECIMAL(12,2)),
    CAST(X2 AS SIGNED),
    CAST(X3 AS SIGNED),
    CAST(X4 AS SIGNED),
    CAST(X5 AS SIGNED),
    CAST(X6 AS SIGNED),
    CAST(X7 AS SIGNED),
    CAST(X8 AS SIGNED),
    CAST(X9 AS SIGNED),
    CAST(X10 AS SIGNED),
    CAST(X11 AS SIGNED),
    CAST(X12 AS DECIMAL(12,2)),
    CAST(X13 AS DECIMAL(12,2)),
    CAST(X14 AS DECIMAL(12,2)),
    CAST(X15 AS DECIMAL(12,2)),
    CAST(X16 AS DECIMAL(12,2)),
    CAST(X17 AS DECIMAL(12,2)),
    CAST(X18 AS DECIMAL(12,2)),
    CAST(X19 AS DECIMAL(12,2)),
    CAST(X20 AS DECIMAL(12,2)),
    CAST(X21 AS DECIMAL(12,2)),
    CAST(X22 AS DECIMAL(12,2)),
    CAST(X23 AS DECIMAL(12,2)),
    CAST(Y AS SIGNED)
FROM raw_credit_customers
WHERE TRIM(`ï»¿`) REGEXP '^[0-9]+$';

SELECT COUNT(*) AS total_clean_records
FROM clean_credit_customers;

SELECT *
FROM clean_credit_customers
LIMIT 10;

SELECT
    COUNT(*) AS total_records,
    SUM(ID IS NULL) AS missing_ID,
    SUM(LIMIT_BAL IS NULL) AS missing_limit,
    SUM(SEX IS NULL) AS missing_sex,
    SUM(EDUCATION IS NULL) AS missing_education,
    SUM(MARRIAGE IS NULL) AS missing_marriage,
    SUM(AGE IS NULL) AS missing_age,
    SUM(default_payment IS NULL) AS missing_default
FROM clean_credit_customers;

SELECT
    ID,
    COUNT(*) AS duplicate_count
FROM clean_credit_customers
GROUP BY ID
HAVING COUNT(*) > 1;

SELECT COUNT(DISTINCT ID) AS unique_customers
FROM clean_credit_customers;

SELECT
    COUNT(*) AS total_records,
    MIN(ID) AS first_customer_id,
    MAX(ID) AS last_customer_id,
    AVG(AGE) AS average_age,
    AVG(LIMIT_BAL) AS average_credit_limit
FROM clean_credit_customers;

SELECT
    COUNT(*) AS total_records,
    SUM(ID IS NULL) AS missing_ID,
    SUM(LIMIT_BAL IS NULL) AS missing_limit,
    SUM(SEX IS NULL) AS missing_sex,
    SUM(EDUCATION IS NULL) AS missing_education,
    SUM(MARRIAGE IS NULL) AS missing_marriage,
    SUM(AGE IS NULL) AS missing_age,
    SUM(default_payment IS NULL) AS missing_default
FROM clean_credit_customers;

SELECT
    MIN(AGE) AS minimum_age,
    MAX(AGE) AS maximum_age,
    AVG(AGE) AS average_age
FROM clean_credit_customers;

SELECT SEX, COUNT(*) AS total_customers
FROM clean_credit_customers
GROUP BY SEX
ORDER BY SEX;

SELECT EDUCATION, COUNT(*) AS total_customers
FROM clean_credit_customers
GROUP BY EDUCATION
ORDER BY EDUCATION;

SELECT MARRIAGE, COUNT(*) AS total_customers
FROM clean_credit_customers
GROUP BY MARRIAGE
ORDER BY MARRIAGE;

SELECT
    default_payment,
    COUNT(*) AS total_customers
FROM clean_credit_customers
GROUP BY default_payment;

SELECT
    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    SUM(default_payment = 0) AS non_defaulters,

    ROUND(
        SUM(default_payment = 1) * 100.0 / COUNT(*),
        2
    ) AS default_rate_percentage

FROM clean_credit_customers;

SELECT
    CASE
        WHEN AGE < 25 THEN 'Under 25'
        WHEN AGE BETWEEN 25 AND 34 THEN '25-34'
        WHEN AGE BETWEEN 35 AND 44 THEN '35-44'
        WHEN AGE BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END AS age_group,

    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        AVG(default_payment) * 100,
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY age_group
ORDER BY MIN(AGE);


SELECT
    SEX,
    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        AVG(default_payment) * 100,
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY SEX;

SELECT
    EDUCATION,

    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        AVG(default_payment) * 100,
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY EDUCATION
ORDER BY default_rate DESC;

SELECT
    PAY_0 AS repayment_status,

    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        AVG(default_payment) * 100,
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY PAY_0

ORDER BY PAY_0;

SELECT
    'PAY_0' AS repayment_month,
    ROUND(AVG(PAY_0), 2) AS avg_repayment_status
FROM clean_credit_customers

UNION ALL

SELECT
    'PAY_2',
    ROUND(AVG(PAY_2), 2)
FROM clean_credit_customers

UNION ALL

SELECT
    'PAY_3',
    ROUND(AVG(PAY_3), 2)
FROM clean_credit_customers

UNION ALL

SELECT
    'PAY_4',
    ROUND(AVG(PAY_4), 2)
FROM clean_credit_customers

UNION ALL

SELECT
    'PAY_5',
    ROUND(AVG(PAY_5), 2)
FROM clean_credit_customers

UNION ALL

SELECT
    'PAY_6',
    ROUND(AVG(PAY_6), 2)
FROM clean_credit_customers;


SELECT
    repayment_month,
    repayment_status,
    COUNT(*) AS total_customers,
    SUM(default_payment) AS defaulters,

    ROUND(
        AVG(default_payment) * 100,
        2
    ) AS default_rate

FROM (
    SELECT 'PAY_0' AS repayment_month,
           PAY_0 AS repayment_status,
           default_payment
    FROM clean_credit_customers

    UNION ALL

    SELECT 'PAY_2', PAY_2, default_payment
    FROM clean_credit_customers

    UNION ALL

    SELECT 'PAY_3', PAY_3, default_payment
    FROM clean_credit_customers

    UNION ALL

    SELECT 'PAY_4', PAY_4, default_payment
    FROM clean_credit_customers

    UNION ALL

    SELECT 'PAY_5', PAY_5, default_payment
    FROM clean_credit_customers

    UNION ALL

    SELECT 'PAY_6', PAY_6, default_payment
    FROM clean_credit_customers

) AS repayment_history

GROUP BY repayment_month, repayment_status

ORDER BY repayment_month, repayment_status;

SELECT
    CASE
        WHEN LIMIT_BAL < 50000 THEN 'Below 50K'
        WHEN LIMIT_BAL < 100000 THEN '50K-100K'
        WHEN LIMIT_BAL < 200000 THEN '100K-200K'
        WHEN LIMIT_BAL < 300000 THEN '200K-300K'
        ELSE '300K and above'
    END AS credit_limit_group,

    COUNT(*) AS total_customers,

    SUM(default_payment) AS defaulters,

    ROUND(
        AVG(default_payment) * 100, 2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY credit_limit_group

ORDER BY default_rate DESC;

SELECT
    ROUND(AVG(BILL_AMT1), 2) AS avg_bill_month1,
    ROUND(AVG(BILL_AMT2), 2) AS avg_bill_month2,
    ROUND(AVG(BILL_AMT3), 2) AS avg_bill_month3,
    ROUND(AVG(BILL_AMT4), 2) AS avg_bill_month4,
    ROUND(AVG(BILL_AMT5), 2) AS avg_bill_month5,
    ROUND(AVG(BILL_AMT6), 2) AS avg_bill_month6
FROM clean_credit_customers;

SELECT
    ROUND(AVG(PAY_AMT1), 2) AS avg_payment_month1,
    ROUND(AVG(PAY_AMT2), 2) AS avg_payment_month2,
    ROUND(AVG(PAY_AMT3), 2) AS avg_payment_month3,
    ROUND(AVG(PAY_AMT4), 2) AS avg_payment_month4,
    ROUND(AVG(PAY_AMT5), 2) AS avg_payment_month5,
    ROUND(AVG(PAY_AMT6), 2) AS avg_payment_month6
FROM clean_credit_customers;

SELECT
    default_payment,
    COUNT(*) AS total_customers,
    ROUND(AVG(PAY_AMT1), 2) AS avg_payment_1,
    ROUND(AVG(PAY_AMT2), 2) AS avg_payment_2,
    ROUND(AVG(PAY_AMT3), 2) AS avg_payment_3,
    ROUND(AVG(PAY_AMT4), 2) AS avg_payment_4,
    ROUND(AVG(PAY_AMT5), 2) AS avg_payment_5,
    ROUND(AVG(PAY_AMT6), 2) AS avg_payment_6
FROM clean_credit_customers
GROUP BY default_payment;

SELECT
    CASE
        WHEN LIMIT_BAL < 50000 THEN 'Low Credit Limit'
        WHEN LIMIT_BAL < 200000 THEN 'Medium Credit Limit'
        ELSE 'High Credit Limit'
    END AS credit_segment,

    default_payment,
    COUNT(*) AS total_customers,

    ROUND(AVG(LIMIT_BAL), 2) AS avg_credit_limit,

    ROUND(
        AVG(default_payment) * 100, 2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY
    credit_segment,
    default_payment

ORDER BY
    credit_segment,
    default_payment;
    
    SELECT
    CASE
        WHEN LIMIT_BAL < 50000 THEN 'Low Credit Limit'
        WHEN LIMIT_BAL < 200000 THEN 'Medium Credit Limit'
        ELSE 'High Credit Limit'
    END AS credit_segment,

    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        SUM(default_payment = 1) * 100.0 / COUNT(*),
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY credit_segment

ORDER BY default_rate DESC;

SELECT
    CASE
        WHEN LIMIT_BAL < 50000 THEN 'Low Credit Limit'
        WHEN LIMIT_BAL < 200000 THEN 'Medium Credit Limit'
        ELSE 'High Credit Limit'
    END AS credit_segment,

    COUNT(*) AS total_customers,

    SUM(default_payment = 1) AS defaulters,

    ROUND(
        SUM(default_payment = 1) * 100.0 / COUNT(*),
        2
    ) AS default_rate

FROM clean_credit_customers

GROUP BY credit_segment
ORDER BY default_rate DESC;