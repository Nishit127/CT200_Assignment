# CardioTrack CT-200 QA Test Case Generator

## Overview

This project is a FastAPI backend that parses the CardioTrack CT-200 technical manual, stores it in a versioned SQLite database, allows browsing and searching of document sections, creates version-pinned selections, generates QA test cases using Google Gemini, and detects whether generated test cases become stale after the document changes.

---

## Features

- Parse CT200 manual
- Store document in SQLite
- Version 1 and Version 2 support
- Search document sections
- Browse document nodes
- Create version-pinned selections
- Generate QA test cases using Gemini
- Store generated outputs
- Detect stale test cases after document updates

---

## Tech Stack

- FastAPI
- SQLAlchemy
- SQLite
- Google Gemini API
- Python

---

## Installation

```bash
git clone <repository-url>

cd CT200_Assignment

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt
```

---

## Run

```bash
uvicorn app.main:app --reload
```

Swagger

```
http://127.0.0.1:8000/docs
```

---

## API Flow

1. POST /ingest

2. POST /ingest-v2

3. GET /nodes

4. GET /search

5. POST /selection

6. POST /generate/{selection_id}

7. GET /generations

8. GET /staleness/{selection_id}

---

## Future Improvements

- Parent-child hierarchy
- MongoDB storage
- Better semantic version matching
- Structured LLM JSON validation
- Automatic regeneration of stale test cases