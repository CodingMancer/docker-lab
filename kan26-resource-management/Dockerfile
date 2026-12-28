FROM python:3.12.16-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN groupadd --gid 10001 workload \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin workload
COPY workload.py ./workload.py
USER 10001:10001
ENTRYPOINT ["python", "workload.py"]
CMD ["idle", "--duration", "20"]
