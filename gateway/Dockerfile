FROM python:3.11-slim AS classifier-builder

WORKDIR /build
COPY classifier/requirements.txt .
RUN pip install -r requirements.txt
COPY classifier/ .
RUN python train.py --output model.pkl


FROM python:3.11-slim

WORKDIR /app
COPY gateway/requirements.txt .
RUN pip install -r requirements.txt
COPY gateway/ .
COPY --from=classifier-builder /build/model.pkl .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
