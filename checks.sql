SELECT extract_date, COUNT(*) AS snapshots
FROM rating_snapshot
GROUP BY extract_date
ORDER BY extract_date;

SELECT e.fhrsid, e.business_name, b.name AS business_type, e.address_line1
FROM establishment e
JOIN business_type b USING (business_type_id)
WHERE e.postcode IS NULL
  AND b.name IN ('Restaurant/Cafe/Canteen', 'Takeaway/sandwich shop');

SELECT COUNT(*) AS has_postcode_no_location
FROM establishment
WHERE postcode IS NOT NULL
  AND (latitude IS NULL OR longitude IS NULL);

SELECT COUNT(*) AS rated_without_scores
FROM rating_snapshot
WHERE rating_status = 'Rated'
  AND (hygiene_score IS NULL OR structural_score IS NULL OR confidence_score IS NULL);

SELECT business_name, postcode, COUNT(*) AS copies
FROM establishment
WHERE postcode IS NOT NULL
GROUP BY business_name, postcode
HAVING COUNT(*) > 1
ORDER BY copies DESC;

SELECT fhrsid, business_name, postcode
FROM establishment
WHERE postcode IS NOT NULL
  AND postcode NOT LIKE 'EX%';