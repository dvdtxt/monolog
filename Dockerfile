FROM python:3.12-slim

WORKDIR /blog

RUN addgroup --system blog && adduser --system --ingroup blog blog

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY posts/ ./posts/

RUN chown -R blog:blog /blog

USER blog

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
