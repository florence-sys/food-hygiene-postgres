import pandas as pd

df = pd.read_xml("C:\Users\HOME LAB\Downloads\food project docs\data\FHRS073en-GB.xml",xpath-"//EstablishmentDetail")

print("Rows and columns:",df.shape)
print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())

print("\nRatings and how often each appears:")
print(df["RatingValue"].value_counts(dropna=False))

print("\nMissing values per column:")
print(df.isna().sum())