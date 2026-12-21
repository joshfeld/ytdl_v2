# syntax=docker/dockerfile:1
FROM python:3.14
WORKDIR /ytdl
ENV FLASK_APP=ytdl.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install ffmpeg -y
COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt
RUN pip install "yt-dlp[default]" deno
EXPOSE 5050
COPY . .
CMD ["flask", "run"]