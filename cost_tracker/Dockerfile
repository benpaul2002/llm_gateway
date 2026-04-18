FROM python:3.11-slim

WORKDIR /app

COPY cost_tracker/requirements.txt .
RUN pip install -r requirements.txt

COPY cost_tracker/ .

CMD ["python", "main.py"]
