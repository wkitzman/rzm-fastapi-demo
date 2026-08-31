from fastapi import FastAPI

app = FastAPI(title="RZM FastAPI demo")


@app.get("/")
def root():
    return {"message": "Czesc z Azure! To moje FastAPI na zywo.", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok"}
