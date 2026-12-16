# Exeter food hygiene ratings in PostgreSQL

This project loads the Food Standards Agency's food hygiene ratings for Exeter into a PostgreSQL database, checks the data's quality, and keeps a dated snapshot of every rating so changes can be tracked over time. A Python script does the import, and you can rerun it safely whenever the FSA publishes a new file.

## Data

The data comes from the [Food Hygiene Rating Scheme open data](https://ratings.food.gov.uk/open-data) published by the Food Standards Agency. This project uses the Exeter City Council file:

https://ratings.food.gov.uk/api/open-data-files/FHRS073en-GB.xml

Contains public sector information licensed under the Open Government Licence v3.0.

The import script downloads the file into `data/` each time it runs, so the raw data isn't stored in this repository.

## What's in the repository

| File | What it does |
|---|---|
| `explore.py` | First look at the XML in pandas: row counts, rating breakdown, missing values |
| `schema.sql` | Creates the four tables, with keys and rules |
| `import.py` | Downloads the file, cleans it and loads it in one transaction |
| `checks.sql` | Six data-quality checks to run after each import |
| `safe_change.sql` | The preview, BEGIN, compare, then COMMIT or ROLLBACK pattern, plus tests that try to break the table rules |
| `CHANGELOG.md` | What I did at each step, including what went wrong |

## Database design

- `local_authority` holds the council that publishes the ratings.
- `business_type` holds the categories, such as Restaurant/Cafe/Canteen and Takeaway/sandwich shop.
- `establishment` has one row per business, with its address, postcode and map coordinates.
- `rating_snapshot` has one row per business per extract date. Its primary key is `(fhrsid, extract_date)`, so each new file adds a snapshot instead of overwriting the last one.

The database itself rejects bad rows:

- A rating must be between 0 and 5, and scores can't be negative.
- The status must be `Rated`, `AwaitingInspection` or `Exempt`.
- A `Rated` business must have both a rating value and a rating date, and an unrated one must have neither (`rated_needs_value`, `rated_needs_date`).
- Latitude and longitude must be in a valid range.
- A business can only have one snapshot per extract date.

## How to run it

You need Python 3 and PostgreSQL. I used Python 3.13, PostgreSQL 19 and pgAdmin 4 on Windows.

1. Install the packages:
   ```
   py -m pip install pandas lxml "psycopg[binary]"
   ```
2. In pgAdmin, create a database called `food_hygiene`.
3. Open the Query Tool on `food_hygiene` and run `schema.sql` once.
4. From the project folder, run:
   ```
   py import.py
   ```
   The script asks for your PostgreSQL password, so it never stores it in the code.
5. Run the queries in `checks.sql` one at a time.

Running `import.py` again on the same file adds no new snapshots. The script checks that the snapshot count matches the number of businesses in the file. If it doesn't, it rolls the whole import back.

## Data quality checks

Results for the extract dated 12 December 2026 (1,116 businesses):

| Check | Result |
|---|---|
| Snapshots loaded for the extract | 1116 of 1116 |
| Restaurants and takeaways with no postcode | 5 |
| Postcode present but no map location | 109 |
| Rated businesses missing a score | 0 |
| Same name and postcode more than once | 2 pairs, kept (separate FHRS IDs) |
| Postcodes outside the EX area | 0 |

Rating breakdown for the same extract: 886 rated 5, 87 rated 4, 31 rated 3, 5 rated 2, 10 rated 1, 52 awaiting inspection and 45 exempt.

Where the source data has gaps, I've left them as gaps rather than guess.

## Changing data safely

Every change in `safe_change.sql` follows the same steps:

1. Preview the rows with a `SELECT`.
2. Run the change inside `BEGIN`.
3. Compare the number of rows changed with the preview.
4. `COMMIT` if they match, or `ROLLBACK` if they don't.

The same file has three tests. Each one tries to insert a row that breaks exactly one rule, inside a transaction that's rolled back afterwards, so you can see the database reject it.

## Limitations

- The allowed rating statuses match Exeter's data. Other councils, especially in Scotland, use different values, so the rules would need changing before loading their files.
- 97 businesses have no rating date and no scores. All of them are awaiting inspection or exempt, so this is expected.
- 105 businesses have no postcode, mostly mobile caterers and other catering premises. A further 109 have a postcode but no map coordinates.
- Some premises have more than one FHRS record at the same address. The data doesn't say why, so both records are kept.

## Licence

The code is released under the MIT licence. The data remains under the Open Government Licence v3.0.
