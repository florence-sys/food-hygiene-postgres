# Changelog

## 16 December 2026

- Added `checks.sql`, six data-quality queries I can rerun after every import.
  On the 12 December extract: all 1116 snapshots loaded, no rated business is
  missing a score, and every postcode starts with EX. Five restaurants and
  takeaways have no postcode, and 109 businesses have a postcode but no map
  location. Two names appear twice at the same address (Spice Box on Fore
  Street, Stage on Magdalen Road). Each pair has separate FHRS IDs and
  separate inspection histories, so I've kept both rows rather than guess
  which one is current.
- Added `safe_change.sql`. Any change now starts with a SELECT preview, runs
  inside BEGIN, and is rolled back unless the row count matches the preview.
  The postcode tidy-up preview returned 0 rows, so there was nothing to fix.
- Tested the table rules with rows that break one rule each: a rating of 7,
  a "Rated" row with no value, and a duplicate snapshot. All three were
  rejected. My first test broke two rules at once, so the error named the
  wrong one. I fixed that and gave the two status rules readable names
  (`rated_needs_value`, `rated_needs_date`). `schema.sql` now creates them
  with those names from the start.
- Along the way I found out that pgAdmin saves each statement straight away
  unless I type BEGIN first, and that after an error PostgreSQL ignores
  everything until I run ROLLBACK. A comment that wrapped onto a new line
  without `--` also broke one of my queries.

## 15 December 2026

- Wrote `import.py`. It downloads the Exeter file, checks that the business,
  score and location counts all match the number in the file's header, cleans
  the data and loads it in a single transaction. It reads codes like postcodes
  as text, so pandas can't turn them into numbers. When I ran it a second time
  it added 0 new snapshots and the count stayed at 1116, so it's safe to rerun.
  I type the password in when the script runs; it isn't saved in the code.
- The first connection failed because the `food_hygiene` database didn't exist
  yet; only the default `postgres` one did. I created it in pgAdmin. The next
  run failed because the tables didn't exist, since I hadn't run `schema.sql`
  on that database. Running it in the Query Tool on `food_hygiene` fixed it.
- Wrote `schema.sql` with four tables: local authority, business type,
  establishment and a dated rating snapshot. Each new file adds a snapshot
  rather than overwriting the old one, so ratings can be compared over time.
  CHECK rules stop impossible values, such as a rating above 5 or a "Rated"
  business with no rating date.
- Explored the data in `explore.py`. The file has 1116 businesses: 886 rated 5,
  87 rated 4, 31 rated 3, 5 rated 2, 10 rated 1, 52 awaiting inspection and
  45 exempt. All 97 missing rating dates belong to businesses awaiting
  inspection or exempt, so they aren't errors. 105 businesses have no postcode,
  mostly mobile caterers and other catering premises.
- At first the scores and map coordinates looked 100% missing. They're nested
  inside each business in the XML, so I read them separately: 97 businesses
  have no scores and 213 have no coordinates.
- My first explore script failed with a `unicodeescape` error, caused by
  backslashes in a Windows file path, and I'd also typed `xpath-` instead of
  `xpath=`. I fixed both and moved the file into a `data/` folder in the project.
- Set up Python 3.13, PostgreSQL 19 and pgAdmin 4, and installed pandas, lxml
  and psycopg. `pip` wasn't recognised at first because Python wasn't on PATH;
  using the `py` launcher fixed it.
