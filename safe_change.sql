-- Safe change: preview first, change inside a transaction, compare, then decide.
-- In pgAdmin, highlight one block at a time and press F5.

-- 1. Preview: which postcodes would the tidy-up change?
SELECT fhrsid, postcode, UPPER(TRIM(postcode)) AS tidied
FROM establishment
WHERE postcode <> UPPER(TRIM(postcode));

-- 2. Make the change inside a transaction.
--    Compare "UPDATE n" in Messages with the preview's row count.
--    If they match, run COMMIT instead of ROLLBACK.
BEGIN;
UPDATE establishment
SET postcode = UPPER(TRIM(postcode))
WHERE postcode <> UPPER(TRIM(postcode));
ROLLBACK;


-- Rule tests: each insert breaks exactly one rule and should be rejected.
-- After each expected error, run ROLLBACK; on its own to close the transaction.

-- Test 1: a rating of 7 (should fail rating_snapshot_rating_value_check)
BEGIN;
INSERT INTO rating_snapshot (fhrsid, extract_date, rating_status, rating_value, rating_date, new_rating_pending)
SELECT fhrsid, '2099-01-01', 'Rated', 7, '2026-01-01', false FROM establishment LIMIT 1;
ROLLBACK;

-- Test 2: "Rated" with no rating value (should fail rated_needs_value)
BEGIN;
INSERT INTO rating_snapshot (fhrsid, extract_date, rating_status, rating_value, rating_date, new_rating_pending)
SELECT fhrsid, '2099-01-01', 'Rated', NULL, '2026-01-01', false FROM establishment LIMIT 1;
ROLLBACK;

-- Test 3: a second snapshot for the same business and date (should fail rating_snapshot_pkey)
BEGIN;
INSERT INTO rating_snapshot (fhrsid, extract_date, rating_status, new_rating_pending)
SELECT fhrsid, extract_date, 'Exempt', false FROM rating_snapshot LIMIT 1;
ROLLBACK;
