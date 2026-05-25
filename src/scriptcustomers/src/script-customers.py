import csv
import os
import psycopg2

# Variables d'environnements DockerFile

POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'customers-db-service')
POSTGRES_PORT = os.environ.get('POSTGRES_PORT', 5432)
POSTGRES_USER = os.environ.get('POSTGRES_USER', 'admin')
POSTGRES_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'toto')
POSTGRES_DB = os.environ.get('POSTGRES_DB', 'customers')

# Informations de connexion à la base PostgreSQL

connection = psycopg2.connect(
    host=POSTGRES_HOST,  # Adresse du serveur
    port=POSTGRES_PORT,  # Port du serveur
    database=POSTGRES_DB,  # Nom de la base de données
    user=POSTGRES_USER,  # Utilisateur PostgreSQL
    password=POSTGRES_PASSWORD  # Mot de passe
)
cursor = connection.cursor()


def lecture_fichier():
    fichier = "/app/customers.csv"
    with open(fichier, newline='', encoding='utf-8') as fichier_csv:
        lecture = csv.DictReader(fichier_csv, delimiter=',')
        return list(lecture)


def insert_customers():
    for ligne in lecture_fichier():
        cursor.execute('''INSERT INTO customers (name, phone, email, address, city, postalzip, password, id)
                          VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                          ON CONFLICT (id) DO NOTHING''',
                       (ligne['name'], ligne['phone'], ligne['email'], ligne['address'], ligne['city'],
                        ligne['postalzip'], ligne['password'], ligne['id'])
        )
    connection.commit()
    cursor.close()
    connection.close()


if __name__ == '__main__':
    insert_customers()
