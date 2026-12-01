FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3-flask python3-gunicorn && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app.py .
ENV PORT=8080
EXPOSE 8080

CMD ["/usr/bin/python3", "-m", "gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app:app"]
