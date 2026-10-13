# Super Pickle

## Challenge Information

- Name: Super Pickle
- Category: Web
- Difficulty: Medium
- Points: 200
- Author: Abdullah Hamdan
- Distribution: Black box

## Description

I just made a Super Pickle. What is so special about Pickle that people keep
telling me to avoid it?

## Run with Docker

Set `FLAG` in `.env`, then run:

```sh
docker compose up --build -d
```

Open `http://localhost:3001`. Port 3001 keeps this challenge from conflicting
with the easy challenge on port 3000. The `.env` file is excluded from the
image. The container runs as an unprivileged user with a read-only filesystem
and all capabilities dropped.

## Local development

For PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:FLAG = "InIt{l0c4l_t3st_fl4g}"
.venv\Scripts\python app.py
```
