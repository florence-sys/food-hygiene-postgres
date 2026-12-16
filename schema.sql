CREATE TABLE local_authority (
    la_code   TEXT PRIMARY KEY,      -- '073' for Exeter: text keeps the leading zero
    name      TEXT NOT NULL,
    website   TEXT,
    email     TEXT
);


CREATE TABLE business_type (
    business_type_id  INTEGER PRIMARY KEY,
    name              TEXT NOT NULL
);


CREATE TABLE establishment (
    fhrsid            INTEGER PRIMARY KEY,
    la_business_id    TEXT,
    business_name     TEXT NOT NULL,
    business_type_id  INTEGER NOT NULL REFERENCES business_type (business_type_id),
    la_code           TEXT NOT NULL REFERENCES local_authority (la_code),
    address_line1     TEXT,
    address_line2     TEXT,
    address_line3     TEXT,
    address_line4     TEXT,
    postcode          TEXT,          -- allowed to be empty: mobile caterers etc.
    latitude          NUMERIC(9,6) CHECK (latitude  BETWEEN -90  AND 90),
    longitude         NUMERIC(9,6) CHECK (longitude BETWEEN -180 AND 180)
);


CREATE TABLE rating_snapshot (
    fhrsid              INTEGER NOT NULL REFERENCES establishment (fhrsid),
    extract_date        DATE NOT NULL,
    rating_status       TEXT NOT NULL
                        CHECK (rating_status IN ('Rated', 'AwaitingInspection', 'Exempt')),
    rating_value        SMALLINT CHECK (rating_value BETWEEN 0 AND 5),
    rating_date         DATE,
    hygiene_score       SMALLINT CHECK (hygiene_score >= 0),
    structural_score    SMALLINT CHECK (structural_score >= 0),
    confidence_score    SMALLINT CHECK (confidence_score >= 0),
    new_rating_pending  BOOLEAN NOT NULL,
    PRIMARY KEY (fhrsid, extract_date),

    CONSTRAINT rated_needs_value CHECK ((rating_status = 'Rated') = (rating_value IS NOT NULL)),
    CONSTRAINT rated_needs_date  CHECK ((rating_status = 'Rated') = (rating_date  IS NOT NULL))
);