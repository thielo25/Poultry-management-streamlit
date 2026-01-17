import sqlite3
from datetime import date

# ---------------------------------------
# 1️⃣ Créer ou se connecter à la base
# ---------------------------------------
conn = sqlite3.connect("poulet.db")  # le fichier poulet.db sera créé automatiquement
cursor = conn.cursor()

# ---------------------------------------
# 2️⃣ Créer toutes les tables
# ---------------------------------------
cursor.executescript("""
CREATE TABLE IF NOT EXISTS lot (
    lot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_lot TEXT NOT NULL,
    date_arrivee DATE NOT NULL,
    nombre_initial INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS vaccination (
    vaccin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id INTEGER NOT NULL,
    nom_vaccin TEXT NOT NULL,
    date_prevue DATE,
    date_administree DATE,
    FOREIGN KEY (lot_id) REFERENCES lot(lot_id)
);

CREATE TABLE IF NOT EXISTS mortalite (
    mortalite_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id INTEGER NOT NULL,
    date DATE NOT NULL,
    quantite INTEGER NOT NULL,
    cause TEXT,
    FOREIGN KEY (lot_id) REFERENCES lot(lot_id)
);

CREATE TABLE IF NOT EXISTS abattage (
    abattage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id INTEGER NOT NULL,
    date_abattage DATE NOT NULL,
    quantite_abattue INTEGER NOT NULL,
    FOREIGN KEY (lot_id) REFERENCES lot(lot_id)
);

CREATE TABLE IF NOT EXISTS stock_categorie (
    stock_id INTEGER PRIMARY KEY AUTOINCREMENT,
    abattage_id INTEGER NOT NULL,
    prix INTEGER NOT NULL,
    quantite_initiale INTEGER NOT NULL,
    FOREIGN KEY (abattage_id) REFERENCES abattage(abattage_id)
);

CREATE TABLE IF NOT EXISTS client (
    client_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT,
    telephone TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS vente (
    vente_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_vente DATE NOT NULL,
    client_id INTEGER NOT NULL,
    stock_id INTEGER NOT NULL,
    quantite INTEGER NOT NULL,
    FOREIGN KEY (client_id) REFERENCES client(client_id),
    FOREIGN KEY (stock_id) REFERENCES stock_categorie(stock_id)
);
""")

conn.commit()

print("✅ Base SQLite 'poulet.db' et tables créées avec succès !")

# ---------------------------------------
# 3️⃣ Fermer la connexion
# ---------------------------------------
conn.close()
