FROM python:3.12-slim
WORKDIR /app
COPY index.html questions.md madlib.md server.py ./
ENV HOST=0.0.0.0 PORT=8888 PYTHONUNBUFFERED=1
EXPOSE 8888
CMD ["python3", "server.py"]
