import pandas as pd

df = pd.read_xml("data/FHRS073en-GB.xml",xpath="//EstablishmentDetail")

print("Rows and columns:",df.shape)
print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())

print("\nRatings and how often each appears:")
print(df["RatingValue"].value_counts(dropna=False))

print("\nMissing values per column:")
print(df.isna().sum())

print("\n--- Check 1: are missing rating dates the unrated businesses? ---")
print(pd.crosstab(df["RatingValue"], df["RatingDate"].isna(),
                  colnames=["RatingDate missing?"]))

print("\n--- Check 2: which businesses have no postcode? ---")
no_postcode = df[df["PostCode"].isna()]
print(no_postcode["BusinessType"].value_counts())

print("\n--- Check 3: read the nested Scores and Geocode properly ---")
scores = pd.read_xml("data/FHRS073en-GB.xml", xpath="//EstablishmentDetail/Scores")
geo = pd.read_xml("data/FHRS073en-GB.xml", xpath="//EstablishmentDetail/Geocode")
print("Scores rows:", scores.shape, "\n", scores.isna().sum())
print("Geocode rows:", geo.shape, "\n", geo.isna().sum())