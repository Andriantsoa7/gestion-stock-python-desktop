import sqlite3
from paths import DB_PATH, ensure_runtime_directories


def _get_connection():
    ensure_runtime_directories()
    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def creer_base_de_donnees():
    """
    Crée la base de données SQLite et les tables nécessaires si elles n'existent pas.
    """
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS produits (
            num_produit TEXT PRIMARY KEY,
            designation TEXT NOT NULL,
            stock INTEGER NOT NULL CHECK(stock >= 0)
        )
        '''
    )

    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS entrees (
            num_bon_entree TEXT PRIMARY KEY,
            num_produit TEXT NOT NULL,
            qte_entree INTEGER NOT NULL CHECK(qte_entree > 0),
            date_entree TEXT NOT NULL,
            FOREIGN KEY (num_produit) REFERENCES produits (num_produit)
        )
        '''
    )

    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS sorties (
            num_bon_sortie TEXT PRIMARY KEY,
            num_produit TEXT NOT NULL,
            qte_sortie INTEGER NOT NULL CHECK(qte_sortie > 0),
            date_sortie TEXT NOT NULL,
            FOREIGN KEY (num_produit) REFERENCES produits (num_produit)
        )
        '''
    )

    conn.commit()
    conn.close()


if __name__ == '__main__':
    creer_base_de_donnees()
    print(f"La base de données '{DB_PATH.name}' a été préparée avec succès dans : {DB_PATH.parent}")
