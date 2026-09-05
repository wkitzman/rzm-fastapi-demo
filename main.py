import os

import psycopg
from fastapi import FastAPI

app = FastAPI(title="RZM FastAPI demo")

# Connection string do Postgresa (wstrzykiwany przez zmienna srodowiskowa,
# nie zaszyty w kodzie). W Lab 2 przeniesiemy go do Key Vault + Managed Identity.
DATABASE_URL = os.environ.get("DATABASE_URL")


@app.get("/")
def root():
    return {"message": "Czesc z Azure! To moje FastAPI na zywo.", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db")
def db():
    """Laczy sie z Postgresem, zapisuje wizyte i czyta licznik + wersje bazy."""
    if not DATABASE_URL:
        return {"status": "error", "detail": "brak DATABASE_URL"}
    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS visits ("
                "id serial PRIMARY KEY, ts timestamptz DEFAULT now())"
            )
            cur.execute("INSERT INTO visits DEFAULT VALUES")
            cur.execute("SELECT count(*) FROM visits")
            count = cur.fetchone()[0]
            cur.execute("SELECT version()")
            version = cur.fetchone()[0]
        conn.commit()
    return {
        "status": "ok",
        "wizyt_w_bazie": count,
        "postgres": version.split(",")[0],
    }
