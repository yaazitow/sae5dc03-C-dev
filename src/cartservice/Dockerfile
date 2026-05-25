FROM python:3.12-alpine

RUN mkdir /cart /cart/src
COPY ./src /cart/src
COPY ./requirements.txt /cart
RUN  pip install --upgrade pip && pip install -r /cart/requirements.txt
WORKDIR /cart/src
EXPOSE 5000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]

# Utiliser une image Python officielle
#FROM python:3.12-slim

# Définit le répertoire de travail dans le conteneur
#WORKDIR /app

# Copier les fichiers requirements dans le conteneur
#COPY requirements.txt .

# Installer les dépendances Python
#RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
#COPY . .

# Exposer le port sur lequel uvicorn va tourner
#EXPOSE 5000

# Commande pour lancer l'application
#CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]