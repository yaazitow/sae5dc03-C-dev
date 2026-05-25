# Etape 1 : Démarre à partir de l'image python
FROM python:3.12-alpine

RUN mkdir /app
WORKDIR /app

# Etape 4 : Copie de fichiers
COPY requirements.txt ./requirements.txt
COPY customers.csv ./customers.csv
COPY src/script-customers.py ./script-customers.py

RUN pip install --upgrade pip && pip install -r /app/requirements.txt
RUN chmod +x /app/script-customers.py

EXPOSE 5000
ENTRYPOINT ["python", "script-customers.py"]
