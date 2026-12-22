import io
import os
import pandas as pd
import psycopg
from dotenv import load_dotenv

COLUMNS = ["hospital", "code", "description", "setting", "billing_class", "modifiers", "payer" , "plan", "price", "method",]

def connect():
    load_dotenv()
    return psycopg.connect(host="localhost", port=5434, user = os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"], dbname=os.environ['POSTGRES_DB'])
def load_prices(path):
    prices = pd.read_parquet(path)[COLUMNS]
    buffer = io.StringIO()
    prices.to_csv(buffer, index=False, header=False)

    with connect() as conn:
        conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS raw.prices (
                hospital text, code text, description text, setting text,
                billing_class text, modifiers text, payer text, plan text,
                price numeric, method text
            )
        """)
        conn.execute("TRUNCATE raw.prices")
        with conn.cursor().copy("COPY raw.prices FROM STDIN WITH (FORMAT csv)") as copy:
            copy.write(buffer.getvalue())
        count = conn.execute("SELECT count(*) FROM raw.prices").fetchone()[0]
    print(f"Loaded {count:,} rows")

if __name__ == "__main__":
    load_prices("data/clean/prices.parquet")
