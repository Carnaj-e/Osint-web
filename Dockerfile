FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    whois exiftool curl git build-essential \
    libxml2-dev libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

WORKDIR /app
COPY main.py webapp.py ./

ENV PORT=8090
EXPOSE 8090

CMD ["python", "webapp.py"]
