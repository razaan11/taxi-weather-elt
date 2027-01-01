import io
import pandas as pd
import psycopg
from sqlalchemy import create_engine

PARQUET = "data/raw/yellow_tripdata_2026-10.parquet"
DB = "host=localhost port=5432 dbname=warehouse user=postgres password=devpass"
engine = create_engine("postgresql+psycopg://postgres:devpass@localhost:5432/warehouse")

df = pd.read_parquet(PARQUET)
print("rows in source file", len(df))

# Create the table with the right columns, and no rows yet
df.head(0).to_sql("yellow_trips", engine, schema="raw", if_exists="replace", index=False)

# Write the data as CSV text and send it to PostgreSQL in one COPY
buf = io.StringIO()
df.to_csv(buf, index=False, header=False)
buf.seek(0)

with psycopg.connect(DB) as conn:
    with conn.cursor() as cur:
        with cur.copy("COPY raw.yellow_trips FROM STDIN WITH (FORMAT csv)") as copy:
            copy.write(buf.getvalue())

with engine.connect() as c:
    count = c.exec_driver_sql("SELECT COUNT(*) FROM raw.yellow_trips").scalar()
print("Rows in raw.yellow_trips:", count)