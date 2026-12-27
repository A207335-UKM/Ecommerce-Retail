CREATE EXTENSION IF NOT EXISTS vector;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE ROLE engineer LOGIN;
CREATE ROLE analyst LOGIN;
CREATE SCHEMA silver AUTHORIZATION engineer;
CREATE SCHEMA gold AUTHORIZATION engineer;
REVOKE ALL ON SCHEMA silver, gold FROM PUBLIC;
GRANT USAGE ON SCHEMA gold TO analyst;
SET ROLE engineer;
CREATE TABLE silver.reviews (
 review_id text PRIMARY KEY, channel text NOT NULL, body text NOT NULL, focus text NOT NULL,
 neg integer CHECK(neg>=0), review_date date, votes integer CHECK(votes>=0),
 holiday text, offset_days integer CHECK(abs(offset_days)<=2),
 embedding vector(384) NOT NULL, focus_vector vector(384) NOT NULL,
 topic text NOT NULL, similarity double precision NOT NULL
);
RESET ROLE;
