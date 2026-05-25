import csv
import os
import psycopg2

LISTE_CATEGORIE = []

# Variables d'environnements DockerFile

POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'product-db-service')
POSTGRES_PORT = os.environ.get('POSTGRES_PORT', 5432)
POSTGRES_USER = os.environ.get('POSTGRES_USER', 'admin')
POSTGRES_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'toto')
POSTGRES_DB = os.environ.get('POSTGRES_DB', 'products')

# Informations de connexion à la base PostgreSQL

connection = psycopg2.connect(
    host=POSTGRES_HOST,  # Adresse du serveur
    port=POSTGRES_PORT,   # Port du serveur
    database=POSTGRES_DB,  # Nom de la base de données
    user=POSTGRES_USER,  # Utilisateur PostgreSQL
    password=POSTGRES_PASSWORD # Mot de passe
)
cursor = connection.cursor()

def lecture_fichier():
    fichier = "/app/products.csv"
    with open(fichier, newline='', encoding='utf-8') as fichier_csv:
        lecture = csv.DictReader(fichier_csv, delimiter=';')
        return list(lecture)


def insert_products():
    for ligne in lecture_fichier():
        cursor.execute(
            '''INSERT INTO products (name, description, price, id)
               VALUES (%s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING''',
            (ligne['name'], ligne['description'], ligne['price'], ligne['id'])
        )
    connection.commit()


def insert_categories():
    for ligne in lecture_fichier():
        for i in ligne['categories'].split('|'):
            if i not in LISTE_CATEGORIE:
                LISTE_CATEGORIE.append(i)

    for categorie in LISTE_CATEGORIE:
        cursor.execute(
            '''INSERT INTO categories (name, description)
               VALUES (%s, %s)
               ON CONFLICT (name) DO NOTHING''',
            (categorie, categorie)
        )
    connection.commit()


def insert_product_category():
    for ligne in lecture_fichier():
        product = ligne['id']
        categories = ligne['categories'].split('|')
        for cat in LISTE_CATEGORIE:
            if cat in categories:
                cursor.execute(
                    '''INSERT INTO product_category (product, category)
                       VALUES (%s, %s)''',
                    (product, cat)
                )
    connection.commit()


if __name__ == '__main__':
    insert_products()
    insert_categories()
    insert_product_category()

    cursor.close()
    connection.close()
