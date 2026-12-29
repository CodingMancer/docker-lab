FROM python:3.12.16-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN groupadd --gid 10001 opslab \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin opslab \
    && mkdir -p /data \
    && chown 10001:10001 /data \
    && chmod 0700 /data
COPY app.py ./app.py
USER 10001:10001
CMD ["python", "app.py", "serve"]
