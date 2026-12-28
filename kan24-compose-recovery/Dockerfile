FROM python:3.12.16-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN groupadd --gid 10001 counter \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin counter \
    && mkdir -p /data \
    && chown 10001:10001 /data \
    && chmod 0700 /data
COPY --chown=10001:10001 app.py ./app.py
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=5 CMD ["python", "app.py", "--healthcheck"]
CMD ["python", "app.py"]
