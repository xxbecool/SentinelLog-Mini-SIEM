FROM python:3.11-slim

WORKDIR /srv

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/app backend/app
COPY backend/docker-entrypoint.sh backend/docker-entrypoint.sh
COPY database database
COPY parsers parsers
COPY detection_engine detection_engine
COPY correlation correlation
COPY demo demo

RUN chmod +x backend/docker-entrypoint.sh

WORKDIR /srv/backend
# /srv/backend resolves `app.*`; /srv resolves the repo-root packages
# (parsers, detection_engine, correlation, demo) that app code also imports.
ENV PYTHONPATH=/srv/backend:/srv

EXPOSE 8000

# Applies SQL migrations (idempotent) before starting the API. Binds to
# $PORT when the platform sets one (Railway, Render), else 8000.
CMD ["./docker-entrypoint.sh"]
