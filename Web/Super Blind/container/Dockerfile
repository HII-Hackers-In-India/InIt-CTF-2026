FROM python:3.13-slim

LABEL org.opencontainers.image.title="Super Blind" \
      org.opencontainers.image.description="The catalog search looks harmless, and a filter is watching your input. Some record fields are private. Can you try leaking them?"

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ./
COPY templates ./templates
COPY static ./static

RUN useradd --create-home --uid 10001 ctf && chown -R ctf:ctf /app
USER ctf

ENV PORT=3000 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
EXPOSE 3000
CMD ["gunicorn", "--bind", "0.0.0.0:3000", "--workers", "2", "--threads", "4", "--access-logfile", "-", "app:app"]
