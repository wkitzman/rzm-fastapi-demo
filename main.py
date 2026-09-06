import os

import psycopg
from fastapi import FastAPI

app = FastAPI(title="RZM FastAPI demo")

# Zrodlo connection stringa (priorytet):
#  1. DATABASE_URL w ENV        -> lokalnie / stary sposob (Lab 1)
#  2. Key Vault przez KEYVAULT_URL + Managed Identity -> produkcja (Lab 2, bez hasla w configu)
KEYVAULT_URL = os.environ.get("KEYVAULT_URL")
DB_SECRET_NAME = os.environ.get("DB_SECRET_NAME", "db-conn")

_cache = {"url": None, "source": None}


def get_db_conn():
    if _cache["url"]:
        return _cache["url"], _cache["source"]
    direct = os.environ.get("DATABASE_URL")
    if direct:
        _cache.update(url=direct, source="ENV (DATABASE_URL)")
        return _cache["url"], _cache["source"]
    if KEYVAULT_URL:
        # DefaultAzureCredential w Container Apps uzyje system-assigned Managed Identity
        from azure.identity import DefaultAzureCredential
        from azure.keyvault.secrets import SecretClient

        cred = DefaultAzureCredential()
        client = SecretClient(vault_url=KEYVAULT_URL, credential=cred)
        _cache.update(
            url=client.get_secret(DB_SECRET_NAME).value,
            source="Key Vault (Managed Identity)",
        )
        return _cache["url"], _cache["source"]
    raise RuntimeError("brak DATABASE_URL i KEYVAULT_URL")


@app.get("/")
def root():
    return {"message": "Czesc z Azure! To moje FastAPI na zywo.", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db")
def db():
    """Laczy sie z Postgresem (connection string z Key Vault lub ENV), zapisuje wizyte."""
    conn_str, source = get_db_conn()
    with psycopg.connect(conn_str, connect_timeout=10) as conn:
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
        "connection_z": source,
    }
