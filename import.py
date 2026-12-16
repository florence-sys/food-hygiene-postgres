import getpass
import urllib.request
from pathlib import Path

import pandas as pd
import psycopg

URL = "https://ratings.food.gov.uk/api/open-data-files/FHRS073en-GB.xml"
FILE = Path("data/FHRS073en-GB.xml")
UNRATED_STATUSES = {"AwaitingInspection", "Exempt"}



def download():
    FILE.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(URL, FILE)
    print("Downloaded", FILE)


def read_data():
    header = pd.read_xml(FILE, xpath="//Header")
    extract_date = pd.to_datetime(header.loc[0, "ExtractDate"]).date()
    item_count = int(header.loc[0, "ItemCount"])

    text_cols = {"LocalAuthorityCode": str, "LocalAuthorityBusinessID": str, "PostCode": str}
    est = pd.read_xml(FILE, xpath="//EstablishmentDetail", dtype=text_cols)
    scores = pd.read_xml(FILE, xpath="//EstablishmentDetail/Scores")
    geo = pd.read_xml(FILE, xpath="//EstablishmentDetail/Geocode")

    if not (len(est) == len(scores) == len(geo) == item_count):
        raise SystemExit(
            f"Row counts don't match (header {item_count}, businesses {len(est)}, "
            f"scores {len(scores)}, locations {len(geo)}). Stopping before loading."
        )

    est = est.drop(columns=["Scores", "Geocode"]).join(scores).join(geo)
    print(f"Read {len(est)} businesses, extract date {extract_date}")
    return est, extract_date



def clean(df):
    numeric = pd.to_numeric(df["RatingValue"], errors="coerce")
    df["rating_status"] = df["RatingValue"].where(numeric.isna(), "Rated").astype(str)
    df["rating_value"] = numeric.astype("Int64")

    unexpected = set(df["rating_status"]) - UNRATED_STATUSES - {"Rated"}
    if unexpected:
        raise SystemExit(f"Unexpected rating statuses {unexpected}. Stopping so the schema can be reviewed.")

    df["RatingDate"] = pd.to_datetime(df["RatingDate"], errors="coerce").dt.date
    df["NewRatingPending"] = df["NewRatingPending"].astype(str).str.lower() == "true"
    for col in ["Hygiene", "Structural", "ConfidenceInManagement"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    return df


def py(value):
    if value is None or pd.isna(value):
        return None
    return value.item() if hasattr(value, "item") else value


def rows(df, cols):
    return [tuple(py(v) for v in row) for row in df[cols].itertuples(index=False)]


# 5 + 6. Load everything in one transaction, then verify
def load(df, extract_date):
    df["extract_date"] = extract_date
    password = getpass.getpass("PostgreSQL password: ")

    with psycopg.connect(host="localhost", dbname="food_hygiene",
                         user="postgres", password=password) as conn:
        with conn.cursor() as cur:
            cur.executemany("""
                INSERT INTO local_authority (la_code, name, website, email)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (la_code) DO UPDATE
                SET name = EXCLUDED.name, website = EXCLUDED.website, email = EXCLUDED.email
            """, rows(df.drop_duplicates("LocalAuthorityCode"),
                      ["LocalAuthorityCode", "LocalAuthorityName",
                       "LocalAuthorityWebSite", "LocalAuthorityEmailAddress"]))

            cur.executemany("""
                INSERT INTO business_type (business_type_id, name)
                VALUES (%s, %s)
                ON CONFLICT (business_type_id) DO UPDATE SET name = EXCLUDED.name
            """, rows(df.drop_duplicates("BusinessTypeID"), ["BusinessTypeID", "BusinessType"]))

            cur.executemany("""
                INSERT INTO establishment (fhrsid, la_business_id, business_name, business_type_id,
                    la_code, address_line1, address_line2, address_line3, address_line4,
                    postcode, latitude, longitude)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (fhrsid) DO UPDATE SET
                    la_business_id = EXCLUDED.la_business_id,
                    business_name = EXCLUDED.business_name,
                    business_type_id = EXCLUDED.business_type_id,
                    la_code = EXCLUDED.la_code,
                    address_line1 = EXCLUDED.address_line1,
                    address_line2 = EXCLUDED.address_line2,
                    address_line3 = EXCLUDED.address_line3,
                    address_line4 = EXCLUDED.address_line4,
                    postcode = EXCLUDED.postcode,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude
            """, rows(df, ["FHRSID", "LocalAuthorityBusinessID", "BusinessName", "BusinessTypeID",
                           "LocalAuthorityCode", "AddressLine1", "AddressLine2", "AddressLine3",
                           "AddressLine4", "PostCode", "Latitude", "Longitude"]))

            cur.execute("SELECT COUNT(*) FROM rating_snapshot WHERE extract_date = %s", (extract_date,))
            before = cur.fetchone()[0]

            cur.executemany("""
                INSERT INTO rating_snapshot (fhrsid, extract_date, rating_status, rating_value,
                    rating_date, hygiene_score, structural_score, confidence_score, new_rating_pending)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (fhrsid, extract_date) DO NOTHING
            """, rows(df, ["FHRSID", "extract_date", "rating_status", "rating_value", "RatingDate",
                           "Hygiene", "Structural", "ConfidenceInManagement", "NewRatingPending"]))

            cur.execute("SELECT COUNT(*) FROM rating_snapshot WHERE extract_date = %s", (extract_date,))
            after = cur.fetchone()[0]

            if after != len(df):
                raise SystemExit(f"Expected {len(df)} snapshots for {extract_date} but found {after}. Rolling back.")

            print(f"New snapshots added: {after - before}")
            print(f"Snapshots for {extract_date}: {after} (matches {len(df)} businesses)")


if __name__ == "__main__":
    download()
    data, extract_date = read_data()
    data = clean(data)
    load(data, extract_date)