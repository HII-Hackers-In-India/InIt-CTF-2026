# Super Blind

## Challenge information

- Name: Super Blind
- Category: Web
- Difficulty: Medium
- Distribution: Black box

## Description

The catalog search looks harmless, and a filter is watching your input. Some
record fields are private. Can you try leaking them?

## Run with Docker

Set `FLAG` in the environment and run:

```sh
docker compose up --build -d
```

Open `http://localhost:3004`.

## Local development

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:FLAG = "InIt{bl1nd_sql_1nj3ct10n_g0brrrrr!@#}"
.venv\Scripts\python app.py
```
