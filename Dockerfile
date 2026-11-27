FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FOCUS_PORT=8422

WORKDIR /app

RUN groupadd --gid 10001 focus \
    && useradd --uid 10001 --gid focus --no-create-home focus \
    && install -d -o focus -g focus /data /data/assets

COPY serve.py accounts.py admin.py admin_data.py cms.py public_cms.py manifest.json ./
COPY site/ ./site/

USER 10001:10001
EXPOSE 8422

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
    CMD ["python", "-c", "import os; from http.client import HTTPConnection; client = HTTPConnection('127.0.0.1', int(os.environ['FOCUS_PORT']), timeout=3); client.request('GET', '/healthz'); assert client.getresponse().status == 200; client.close()"]

CMD ["python", "serve.py", "--bind", "0.0.0.0", "--data-dir", "/data", "--asset-cache", "/data/assets", "--no-open"]
