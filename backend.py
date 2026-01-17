import sqlite3
from datetime import date

# ---------------------------------------
# 1️⃣ Connexion à la base
# ---------------------------------------
conn = sqlite3.connect("poulet.db")
cursor = conn.cursor()

# ---------------------------------------
# 2️⃣ Fonctions utiles pour ajouter des données
# ---------------------------------------

def ajouter_lot(nom_lot, date_arrivee, nombre_initial):
    cursor.execute("""
    INSERT INTO lot (nom_lot, date_arrivee, nombre_initial)
    VALUES (?, ?, ?)""", (nom_lot, date_arrivee, nombre_initial))
    conn.commit()
    return cursor.lastrowid

def ajouter_vaccination(lot_id, nom_vaccin, date_prevue=None, date_administree=None):
    cursor.execute("""
    INSERT INTO vaccination (lot_id, nom_vaccin, date_prevue, date_administree)
    VALUES (?, ?, ?, ?)""", (lot_id, nom_vaccin, date_prevue, date_administree))
    conn.commit()

def ajouter_mortalite(lot_id, quantite, cause=None):
    cursor.execute("""
    INSERT INTO mortalite (lot_id, date, quantite, cause)
    VALUES (?, ?, ?, ?)""", (lot_id, date.today(), quantite, cause))
    conn.commit()

def ajouter_abattage(lot_id, quantite_abattue):
    cursor.execute("""
    INSERT INTO abattage (lot_id, date_abattage, quantite_abattue)
    VALUES (?, ?, ?)""", (lot_id, date.today(), quantite_abattue))
    conn.commit()
    return cursor.lastrowid

def ajouter_stock(abattage_id, prix, quantite_initiale):
    cursor.execute("""
    INSERT INTO stock_categorie (abattage_id, prix, quantite_initiale)
    VALUES (?, ?, ?)""", (abattage_id, prix, quantite_initiale))
    conn.commit()
    return cursor.lastrowid

def ajouter_client(nom, telephone):
    cursor.execute("""
    INSERT OR IGNORE INTO client (nom, telephone)
    VALUES (?, ?)""", (nom, telephone))
    conn.commit()
    client_id = cursor.execute("SELECT client_id FROM client WHERE telephone=?", (telephone,)).fetchone()[0]
    return client_id

def ajouter_vente(client_id, stock_id, quantite):
    # Vérifie le stock restant
    stock = cursor.execute("""
    SELECT quantite_initiale - COALESCE(SUM(vente.quantite),0) AS restant
    FROM stock_categorie
    LEFT JOIN vente ON stock_categorie.stock_id = vente.stock_id
    WHERE stock_categorie.stock_id=? 
    GROUP BY stock_categorie.stock_id
    """, (stock_id,)).fetchone()
    restant = stock[0] if stock else 0
    if quantite > restant:
        print(f"❌ Vente impossible, stock restant: {restant}")
        return False
    cursor.execute("""
    INSERT INTO vente (date_vente, client_id, stock_id, quantite)
    VALUES (?, ?, ?, ?)""", (date.today(), client_id, stock_id, quantite))
    conn.commit()
    return True

# ---------------------------------------
# 3️⃣ Fonction pour afficher le stock restant par prix
# ---------------------------------------
def afficher_stock(abattage_id):
    print("\n📊 Stock restant par prix :")
    for prix in [4000, 3000]:
        stock = cursor.execute("""
        SELECT quantite_initiale - COALESCE(SUM(vente.quantite),0) AS restant
        FROM stock_categorie
        LEFT JOIN vente ON stock_categorie.stock_id = vente.stock_id
        WHERE stock_categorie.abattage_id=? AND stock_categorie.prix=?
        GROUP BY stock_categorie.stock_id
        """, (abattage_id, prix)).fetchone()
        restant = stock[0] if stock else 0
        print(f"Prix {prix} : {restant} poulets restants")

# ---------------------------------------
# 4️⃣ Exemple d'utilisation
# ---------------------------------------
if __name__ == "__main__":
    lot_id = ajouter_lot("Lot A", date.today(), 100)
    ajouter_vaccination(lot_id, "Vaccin Gumboro")
    ajouter_mortalite(lot_id, 2, "maladie")
    abattage_id = ajouter_abattage(lot_id, 98)
    stock_4000_id = ajouter_stock(abattage_id, 4000, 70)
    stock_3000_id = ajouter_stock(abattage_id, 3000, 28)
    client_id = ajouter_client("Moussa", "771234567")
    ajouter_vente(client_id, stock_4000_id, 5)
    afficher_stock(abattage_id)

# ---------------------------------------
# 5️⃣ Fermer la connexion
# ---------------------------------------
conn.close()
