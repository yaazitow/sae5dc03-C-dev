# Etape 1 : Démarre à partir de l'image officielle PostgreSQL
FROM python:3.12-alpine

RUN mkdir /app
WORKDIR /app

# Etape 4 : Copie de fichiers
COPY requirements.txt ./requirements.txt
COPY products.csv ./products.csv
COPY src/script-products.py ./script-products.py

RUN pip install --upgrade pip && pip install -r /app/requirements.txt
RUN chmod +x /app/script-products.py

ENTRYPOINT ["python", "script-products.py"]
