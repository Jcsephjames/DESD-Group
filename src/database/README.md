# PostgreSQL setup

The [Compose configuration](../../docker-compose.yml) runs PostgreSQL 17 as
the `database` service. It stores the producer and product records used by
the [F1 publication and F2 stock workflows](../camunda/README.md). Camunda
stores its workflow state separately.

The [full Camunda demo](../camunda/README.md#start-the-demo) starts PostgreSQL
automatically. To start only PostgreSQL, run this from the repository root:

```sh
docker compose up -d --wait database
```

The database and user are both `marketplace`. The local development password
defaults to `marketplace_dev`. Set `POSTGRES_PASSWORD` in a root `.env` file
before the first startup to change it. Workers connect to `database:5432`
inside Compose. Host clients connect to `127.0.0.1:5432`.

## Schema and data

On the first start with a new `postgres_data` volume, PostgreSQL runs
[`init/schema.sql`](init/schema.sql). It creates the tables and view with
no seed rows.

- **`producers`** stores the producer identity and farm details, with a
  generated ID and a unique email.
- **`products`** stores listings, stock quantity, seasonal dates and
  certification and publication status. Each listing has a producer ID and
  a unique submission key. F1 writes it after validation and any required
  certificate check. F2 updates quantity and dates for a published listing
  belonging to the supplied producer ID.
- **`certificate_checks`** stores certificate results associated with a
  product. The current F1 worker records a successful check when it first
  publishes an organic listing.
- **`marketplace_products`** shows published listings whose availability
  dates include today, using the database session's Europe/London timezone
  in this setup. Both endpoints are inclusive. Zero-stock listings remain
  visible with `available_for_orders = false`. Best-before dates are stored
  as listing information.

The named volume retains marketplace records after a restart or
`docker compose down`. The initialization script runs only for a new
database volume. Applying schema or password changes to an existing
database requires an explicit database change. `docker compose down -v`
deletes the demo's named volumes and their data.

## Demo producer for F1

With the database running, run this from the repository root. It prints the
numeric ID of the demo producer. Re-running the command returns the same ID.

```sh
docker compose exec -T database psql -XAtq -v ON_ERROR_STOP=1 -U marketplace -d marketplace <<'SQL'
INSERT INTO producers (name, email, farm_name)
VALUES ('Demo Producer', 'desd-demo@example.invalid', 'Demo Farm')
ON CONFLICT (email) DO UPDATE SET email = EXCLUDED.email
RETURNING id;
SQL
```

Use the ID in [F1](../camunda/README.md#run-f1) to publish a listing. Then
enter the same ID in [F2](../camunda/README.md#run-f2-stock-and-seasonal-updates)
to select and update it.

## Check the saved listing

After running F1 or F2, use this query to see the demo producer's published
listings and their saved stock quantities and dates.

```sh
docker compose exec -T database psql -X -v ON_ERROR_STOP=1 -U marketplace -d marketplace <<'SQL'
SELECT p.id, p.name, p.quantity, p.availability_start, p.availability_end
FROM products AS p
JOIN producers AS r ON r.id = p.producer_id
WHERE r.email = 'desd-demo@example.invalid'
  AND p.publication_status = 'published'
ORDER BY p.id DESC;
SQL
```
