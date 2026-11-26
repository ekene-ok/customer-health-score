-- Load the three source tables. Run from the repo root.
CREATE OR REPLACE TABLE accounts AS SELECT * FROM read_csv_auto('data/accounts.csv');
CREATE OR REPLACE TABLE signals AS SELECT * FROM read_csv_auto('data/signals.csv');
CREATE OR REPLACE TABLE renewal_outcomes AS SELECT * FROM read_csv_auto('data/renewal_outcomes.csv');
