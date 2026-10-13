# Super Cookie

## Challenge Information

- Name: Super Cookie
- Category: Web
- Difficulty: Easy
- Points: 100
- Author: Abdullah Hamdan
- Distribution: Black box

## Description

A small office story archive with an administrator area that is restricted to
authorized staff. The cookie is unsafe somewhere, but can I really get the
admin access just because the cookie is weak?


## Run with Docker

```sh
docker compose up --build -d
```

Open `http://localhost:3000`.

Docker Compose reads the required `FLAG` from `.env`. The `.env` file is
excluded from the image build. The challenge uses its configured weak signing
key and administrator route defaults unless overridden in the environment.

Use a deliberately weak wordlist key for `SECRET_KEY`, because cracking the
session-signing key is the intended vulnerability. Keep the deployed key and
admin UUID out of player-facing files.

## Local development

Set `FLAG` in the shell before starting the application. For PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:FLAG = "InIt{l0c4l_t3st_fl4g}"
$env:SECRET_KEY = "your-development-signing-key"
$env:ADMIN_UUID = "your-development-admin-uuid"
.venv\Scripts\python app.py
```
