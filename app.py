import streamlit as st
import sqlite3
from datetime import date
import pandas as pd

# -----------------------------
# Connexion à la base SQLite
# -----------------------------
conn = sqlite3.connect("poulet.db", check_same_thread=False)
cursor = conn.cursor()

# -----------------------------
# Page config et style global
# -----------------------------
st.set_page_config(page_title="🐔 Gestion des poulets", layout="wide")

st.markdown("""
<style>
/* Changer la couleur de fond globale */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(to right, #FFF8E7, #FFE0B2);
}

/* Couleur des titres principaux */
h1, h2, h3, h4 {
    color: #FF6F00;
    font-family: 'Arial Black', sans-serif;
}

/* Couleur des expander sections */
.st-expander > div {
    background-color: #FFECB3;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 15px;
}

/* Boutons stylés */
.stButton>button {
    background-color: #FF6F00;
    color: white;
    font-weight: bold;
    border-radius: 10px;
    padding: 8px 15px;
}

/* Champs input stylés */
.stTextInput>div>div>input, .stNumberInput>div>div>input {
    border-radius: 8px;
    border: 1px solid #FFB74D;
    padding: 5px;
}

/* Tableau DataFrame stylé */
.stDataFrame {
    border: 2px solid #FF6F00;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

st.title("🐔 Gestion des poulets - MVP")

# -----------------------------
# Créer un lot
# -----------------------------
with st.expander("Créer un lot 🆕"):
    with st.form("form_lot"):
        col1, col2 = st.columns(2)
        nom_lot = col1.text_input("Nom du lot")
        nombre_initial = col2.number_input("Nombre de poulets", min_value=1)
        submit_lot = st.form_submit_button("Ajouter le lot")
        if submit_lot:
            cursor.execute("""
                INSERT INTO lot (nom_lot, date_arrivee, nombre_initial)
                VALUES (?, ?, ?)""", (nom_lot, date.today(), nombre_initial))
            conn.commit()
            st.success(f"Lot '{nom_lot}' ajouté avec succès ! 🎉")

# -----------------------------
# Ajouter vaccination
# -----------------------------
with st.expander("Ajouter une vaccination 💉"):
    lots = cursor.execute("SELECT lot_id, nom_lot FROM lot").fetchall()
    if lots:
        lot_options = {f"{nom} (id:{id})": id for id, nom in lots}
        selected_lot_vac = st.selectbox("Choisir un lot", list(lot_options.keys()))
        nom_vaccin = st.text_input("Nom du vaccin")
        if st.button("Ajouter vaccination"):
            lot_id = lot_options[selected_lot_vac]
            cursor.execute("""
                INSERT INTO vaccination (lot_id, nom_vaccin, date_prevue)
                VALUES (?, ?, ?)""", (lot_id, nom_vaccin, date.today()))
            conn.commit()
            st.success("Vaccination ajoutée ✅")
    else:
        st.info("Aucun lot disponible. Créez un lot d'abord.")

# -----------------------------
# Ajouter mortalité
# -----------------------------
with st.expander("Ajouter mortalité ☠️"):
    if lots:
        selected_lot_mort = st.selectbox("Choisir un lot pour mortalité", list(lot_options.keys()), key="mort")
        col1, col2 = st.columns(2)
        quantite_mort = col1.number_input("Nombre de poulets morts", min_value=1)
        cause_mort = col2.text_input("Cause")
        if st.button("Ajouter mortalité"):
            lot_id = lot_options[selected_lot_mort]
            cursor.execute("""
                INSERT INTO mortalite (lot_id, date, quantite, cause)
                VALUES (?, ?, ?, ?)""", (lot_id, date.today(), quantite_mort, cause_mort))
            conn.commit()
            st.success("Mortalité ajoutée ✅")

# -----------------------------
# Abattage et stock
# -----------------------------
with st.expander("Abattage et création du stock 🔪"):
    if lots:
        selected_lot_abt = st.selectbox("Choisir un lot pour abattage", list(lot_options.keys()), key="abt")
        quantite_abt = st.number_input("Quantité à abattre", min_value=1)
        col1, col2 = st.columns(2)
        prix_4000 = col1.number_input("Nombre de poulets à 4000", min_value=0)
        prix_3500 = col2.number_input("Nombre de poulets à 3500", min_value=0)
        if st.button("Abattre"):
            lot_id = lot_options[selected_lot_abt]
            cursor.execute("""
                INSERT INTO abattage (lot_id, date_abattage, quantite_abattue)
                VALUES (?, ?, ?)""", (lot_id, date.today(), quantite_abt))
            abattage_id = cursor.lastrowid
            cursor.execute("INSERT INTO stock_categorie (abattage_id, prix, quantite_initiale) VALUES (?, ?, ?)",
                           (abattage_id, 4000, prix_4000))
            cursor.execute("INSERT INTO stock_categorie (abattage_id, prix, quantite_initiale) VALUES (?, ?, ?)",
                           (abattage_id, 3500, prix_3500))
            conn.commit()
            st.success("Abattage et stock créés ✅")

# -----------------------------
# Vente
# -----------------------------
with st.expander("Vente 🛒"):
    clients = cursor.execute("SELECT client_id, nom, telephone FROM client").fetchall()
    client_options = {f"{nom} ({tel})": cid for cid, nom, tel in clients}
    lots_abt = cursor.execute("SELECT abattage_id FROM abattage").fetchall()
    abattage_ids = [id[0] for id in lots_abt]

    if abattage_ids:
        col1, col2 = st.columns(2)
        nom_client = col1.text_input("Nom du client")
        tel_client = col2.text_input("Téléphone du client")
        selected_abt = st.selectbox("Choisir abattage", abattage_ids)
        prix = st.selectbox("Prix", [4000, 3500])
        quantite_vente = st.number_input("Quantité à vendre", min_value=1)
        if st.button("Ajouter vente"):
            cursor.execute("INSERT OR IGNORE INTO client (nom, telephone) VALUES (?, ?)", (nom_client, tel_client))
            conn.commit()
            client_id = cursor.execute("SELECT client_id FROM client WHERE telephone=?", (tel_client,)).fetchone()[0]
            stock_id = cursor.execute("SELECT stock_id FROM stock_categorie WHERE abattage_id=? AND prix=?",
                                      (selected_abt, prix)).fetchone()[0]
            stock = cursor.execute("""
                SELECT quantite_initiale - COALESCE(SUM(vente.quantite),0) AS restant
                FROM stock_categorie
                LEFT JOIN vente ON stock_categorie.stock_id = vente.stock_id
                WHERE stock_categorie.stock_id=?
                GROUP BY stock_categorie.stock_id
            """, (stock_id,)).fetchone()
            restant = stock[0] if stock else 0
            if quantite_vente > restant:
                st.error(f"❌ Vente impossible, stock restant: {restant}")
            else:
                cursor.execute("INSERT INTO vente (date_vente, client_id, stock_id, quantite) VALUES (?, ?, ?, ?)",
                               (date.today(), client_id, stock_id, quantite_vente))
                conn.commit()
                st.success(f"Vente ajoutée ✅ (Stock restant: {restant - quantite_vente})")

# -----------------------------
# Stock restant avec graphique
# -----------------------------
with st.expander("Stock restant 📊"):
    stocks = cursor.execute("""
    SELECT stock_categorie.abattage_id, stock_categorie.prix,
           stock_categorie.quantite_initiale - COALESCE(SUM(vente.quantite),0) AS restant
    FROM stock_categorie
    LEFT JOIN vente ON stock_categorie.stock_id = vente.stock_id
    GROUP BY stock_categorie.stock_id
    """).fetchall()

    if stocks:
        df = pd.DataFrame(stocks, columns=["Abattage ID", "Prix", "Stock restant"])
        st.dataframe(df)
        chart_data = df.pivot(index="Abattage ID", columns="Prix", values="Stock restant").fillna(0)
        st.bar_chart(chart_data)
    else:
        st.info("Aucun stock disponible.")
