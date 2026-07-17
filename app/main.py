from fastapi import FastAPI
from .database import engine, Base
from .parser import read_pdf, parse_sections
from .routes import router

app = FastAPI(title="CT200 Assignment")

Base.metadata.create_all(bind=engine)

app.include_router(router)


@app.get("/")
def home():
    return {"message": "CT200 API is running"}


@app.get("/read-pdf")
def read_manual():
    text = read_pdf("data/ct200_manual.pdf")
    return {
        "characters": len(text),
        "preview": text[:1000]
    }


@app.get("/sections")
def sections():
    text = read_pdf("data/ct200_manual.pdf")
    return parse_sections(text)