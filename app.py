from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime, timedelta
import random

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configuration de la base de données
DATABASE = 'abonnements.db'

def get_db():
    """Obtenir une connexion à la base de données"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialiser la base de données avec les tables et données de démo"""
    conn = get_db()
    cursor = conn.cursor()

    # Créer les tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            telephone TEXT,
            adresse TEXT,
            societe TEXT,
            date_creation TEXT DEFAULT CURRENT_TIMESTAMP,
            statut TEXT DEFAULT 'actif'
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix_mensuel REAL NOT NULL,
            description TEXT,
            nb_vehicules_max INTEGER,
            fonctionnalites TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS abonnements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            plan_id INTEGER NOT NULL,
            date_debut TEXT NOT NULL,
            date_fin TEXT,
            statut TEXT DEFAULT 'actif',
            renouvellement_auto INTEGER DEFAULT 1,
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (plan_id) REFERENCES plans (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS factures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            abonnement_id INTEGER NOT NULL,
            numero_facture TEXT UNIQUE NOT NULL,
            date_emission TEXT NOT NULL,
            date_echeance TEXT NOT NULL,
            montant_ht REAL NOT NULL,
            tva REAL NOT NULL,
            montant_ttc REAL NOT NULL,
            statut TEXT DEFAULT 'en_attente',
            pdf_path TEXT,
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (abonnement_id) REFERENCES abonnements (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paiements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            facture_id INTEGER NOT NULL,
            date_paiement TEXT NOT NULL,
            montant REAL NOT NULL,
            methode TEXT NOT NULL,
            reference_transaction TEXT,
            statut TEXT DEFAULT 'complete',
            FOREIGN KEY (facture_id) REFERENCES factures (id)
        )
    ''')

    # Vérifier si les données existent déjà
    cursor.execute("SELECT COUNT(*) FROM clients")
    if cursor.fetchone()[0] == 0:
        # Insérer les données de démo
        insert_demo_data(cursor)

    conn.commit()
    conn.close()

def insert_demo_data(cursor):
    """Insérer les données de démonstration"""

    # Plans d'abonnement
    plans = [
        ('Basic', 29.0, 'Suivi basique de géolocalisation', 5, 'Localisation en temps réel, Historique 30 jours, Support email'),
        ('Pro', 79.0, 'Solution professionnelle complète', 20, 'Toutes fonctionnalités Basic, Rapports avancés, Zones géographiques, Support prioritaire'),
        ('Enterprise', 199.0, 'Solution entreprise sur mesure', 100, 'Toutes fonctionnalités Pro, API illimitée, Manager dédié, SLA 99.9%')
    ]

    cursor.executemany('''
        INSERT INTO plans (nom, prix_mensuel, description, nb_vehicules_max, fonctionnalites)
        VALUES (?, ?, ?, ?, ?)
    ''', plans)

    # Clients
    clients = [
        ('Transport Rapide SARL', 'contact@transport-rapide.fr', '+33 1 23 45 67 89', '12 Rue de la Logistique, 75001 Paris', 'Transport Rapide'),
        ('Livraison Express', 'info@livraison-express.fr', '+33 1 23 45 67 90', '45 Avenue du Commerce, 69002 Lyon', 'Livraison Express'),
        ('LogiTrans Pro', 'support@logitrans.fr', '+33 4 56 78 90 12', '8 Boulevard Industriel, 13008 Marseille', 'LogiTrans'),
        ('Véhicules Services', 'contact@vehicules-services.fr', '+33 5 67 89 01 23', '23 Rue des Entreprises, 31000 Toulouse', 'Véhicules Services'),
        ('Distribution Plus', 'hello@distribution-plus.fr', '+33 2 34 56 78 90', '67 Avenue de la Distribution, 44000 Nantes', 'Distribution Plus'),
        ('Société de Transport Martin', 'martin@transport.fr', '+33 3 45 67 89 01', '34 Rue du Transport, 67000 Strasbourg', 'ST Martin'),
        ('Flotte Auto Gestion', 'contact@flotte-auto.fr', '+33 4 56 78 90 12', '56 Avenue des Véhicules, 06000 Nice', 'Flotte Auto'),
        ('Express Coursier', 'info@express-coursier.fr', '+33 1 67 89 01 23', '89 Boulevard Rapide, 92100 Boulogne', 'Express Coursier'),
        ('TransLog Solutions', 'contact@translog.fr', '+33 5 78 90 12 34', '12 Rue Logistique, 33000 Bordeaux', 'TransLog'),
        ('Mobility Services', 'support@mobility-srv.fr', '+33 4 89 01 23 45', '45 Avenue Mobilité, 59000 Lille', 'Mobility Services'),
        ('Entreprise Durand Transport', 'durand@transport.fr', '+33 2 90 12 34 56', '78 Rue Commerce, 35000 Rennes', 'Durand Transport'),
        ('Location Véhicules Pro', 'pro@location-vh.fr', '+33 3 01 23 45 67', '90 Boulevard Location, 21000 Dijon', 'Location Pro'),
        ('Transport International SA', 'intl@transport-sa.fr', '+33 1 12 34 56 78', '23 Avenue Europe, 75016 Paris', 'Transport Intl'),
        ('Logistique Moderne', 'contact@logi-moderne.fr', '+33 4 23 45 67 89', '56 Rue Innovation, 69007 Lyon', 'Logi Moderne'),
        ('CourseRapid', 'hello@courserapid.fr', '+33 5 34 56 78 90', '67 Boulevard Vitesse, 31200 Toulouse', 'CourseRapid'),
        ('Fleet Management Pro', 'contact@fleetmgt.fr', '+33 2 45 67 89 01', '89 Avenue Gestion, 44200 Nantes', 'Fleet Mgt'),
        ('AutoParc Services', 'info@autoparc.fr', '+33 3 56 78 90 12', '12 Rue Parc Auto, 67100 Strasbourg', 'AutoParc'),
        ('VTC Premium', 'premium@vtc.fr', '+33 1 67 89 01 23', '34 Avenue Luxe, 75008 Paris', 'VTC Premium'),
        ('TransExpress 24/7', 'support@transexpress.fr', '+33 4 78 90 12 34', '45 Boulevard Express, 13009 Marseille', 'TransExpress'),
        ('Gestion Flotte Innovante', 'contact@gfi-fleet.fr', '+33 5 89 01 23 45', '67 Rue Innovation, 33200 Bordeaux', 'GFI Fleet')
    ]

    cursor.executemany('''
        INSERT INTO clients (nom, email, telephone, adresse, societe)
        VALUES (?, ?, ?, ?, ?)
    ''', clients)

    # Abonnements (répartis entre les 3 plans)
    for client_id in range(1, 21):
        plan_id = (client_id % 3) + 1  # Répartir entre les 3 plans
        date_debut = (datetime.now() - timedelta(days=random.randint(30, 180))).strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO abonnements (client_id, plan_id, date_debut, statut, renouvellement_auto)
            VALUES (?, ?, ?, 'actif', 1)
        ''', (client_id, plan_id, date_debut))

    # Factures (6 mois d'historique)
    statuts_factures = ['payee', 'payee', 'payee', 'en_attente', 'en_retard']

    for abo_id in range(1, 21):
        # Récupérer les infos de l'abonnement
        cursor.execute('SELECT client_id, plan_id FROM abonnements WHERE id = ?', (abo_id,))
        client_id, plan_id = cursor.fetchone()

        cursor.execute('SELECT prix_mensuel FROM plans WHERE id = ?', (plan_id,))
        prix = cursor.fetchone()[0]

        # Générer 6 factures mensuelles
        for mois in range(6):
            date_emission = (datetime.now() - timedelta(days=150 - mois*30)).strftime('%Y-%m-%d')
            date_echeance = (datetime.now() - timedelta(days=135 - mois*30)).strftime('%Y-%m-%d')
            numero_facture = f"FAC-{datetime.now().year}-{abo_id:03d}-{mois+1:02d}"

            montant_ht = prix
            tva = montant_ht * 0.20
            montant_ttc = montant_ht + tva

            # Plus de factures payées pour les anciens mois
            if mois < 4:
                statut = 'payee'
            else:
                statut = random.choice(statuts_factures)

            cursor.execute('''
                INSERT INTO factures (client_id, abonnement_id, numero_facture, date_emission, 
                                    date_echeance, montant_ht, tva, montant_ttc, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (client_id, abo_id, numero_facture, date_emission, date_echeance, 
                  montant_ht, tva, montant_ttc, statut))

            facture_id = cursor.lastrowid

            # Créer un paiement pour les factures payées
            if statut == 'payee':
                methodes = ['CB', 'Virement', 'Prélèvement']
                date_paiement = (datetime.strptime(date_echeance, '%Y-%m-%d') - timedelta(days=random.randint(1, 5))).strftime('%Y-%m-%d')

                cursor.execute('''
                    INSERT INTO paiements (facture_id, date_paiement, montant, methode, 
                                         reference_transaction, statut)
                    VALUES (?, ?, ?, ?, ?, 'complete')
                ''', (facture_id, date_paiement, montant_ttc, random.choice(methodes), 
                      f"TXN-{random.randint(100000, 999999)}"))


# Routes API
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    conn = get_db()
    cursor = conn.cursor()

    # Revenus du mois en cours
    cursor.execute('''
        SELECT SUM(montant_ttc) FROM factures 
        WHERE strftime('%Y-%m', date_emission) = strftime('%Y-%m', 'now')
    ''')
    revenus_mois = cursor.fetchone()[0] or 0

    # Clients actifs
    cursor.execute("SELECT COUNT(*) FROM clients WHERE statut = 'actif'")
    clients_actifs = cursor.fetchone()[0]

    # Factures en attente
    cursor.execute("SELECT COUNT(*) FROM factures WHERE statut = 'en_attente'")
    factures_attente = cursor.fetchone()[0]

    # Total impayés
    cursor.execute("SELECT SUM(montant_ttc) FROM factures WHERE statut IN ('en_attente', 'en_retard')")
    impayes = cursor.fetchone()[0] or 0

    # Alertes paiements en retard
    cursor.execute('''
        SELECT f.numero_facture, c.nom, f.montant_ttc, f.date_echeance
        FROM factures f
        JOIN clients c ON f.client_id = c.id
        WHERE f.statut = 'en_retard'
        ORDER BY f.date_echeance DESC
        LIMIT 5
    ''')
    alertes = [dict(row) for row in cursor.fetchall()]

    # Évolution revenus (6 derniers mois)
    cursor.execute('''
        SELECT strftime('%Y-%m', date_emission) as mois, SUM(montant_ttc) as total
        FROM factures
        WHERE statut = 'payee'
        GROUP BY mois
        ORDER BY mois DESC
        LIMIT 6
    ''')
    evolution = [dict(row) for row in cursor.fetchall()]
    evolution.reverse()

    # Répartition par plan
    cursor.execute('''
        SELECT p.nom, COUNT(a.id) as nombre
        FROM abonnements a
        JOIN plans p ON a.plan_id = p.id
        WHERE a.statut = 'actif'
        GROUP BY p.nom
    ''')
    repartition = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify({
        'revenus_mois': round(revenus_mois, 2),
        'clients_actifs': clients_actifs,
        'factures_attente': factures_attente,
        'impayes': round(impayes, 2),
        'alertes': alertes,
        'evolution': evolution,
        'repartition': repartition
    })

@app.route('/api/clients', methods=['GET'])
def get_clients():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clients ORDER BY date_creation DESC')
    clients = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(clients)

@app.route('/api/clients/<int:client_id>', methods=['GET'])
def get_client(client_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clients WHERE id = ?', (client_id,))
    client = dict(cursor.fetchone())
    conn.close()
    return jsonify(client)

@app.route('/api/clients', methods=['POST'])
def create_client():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO clients (nom, email, telephone, adresse, societe, statut)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (data['nom'], data['email'], data.get('telephone', ''), 
          data.get('adresse', ''), data.get('societe', ''), 'actif'))
    conn.commit()
    client_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': client_id, 'message': 'Client créé avec succès'}), 201

@app.route('/api/clients/<int:client_id>', methods=['PUT'])
def update_client(client_id):
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE clients 
        SET nom = ?, email = ?, telephone = ?, adresse = ?, societe = ?, statut = ?
        WHERE id = ?
    ''', (data['nom'], data['email'], data.get('telephone', ''), 
          data.get('adresse', ''), data.get('societe', ''), data.get('statut', 'actif'), client_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Client mis à jour avec succès'})

@app.route('/api/plans', methods=['GET'])
def get_plans():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM plans')
    plans = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(plans)

@app.route('/api/abonnements', methods=['GET'])
def get_abonnements():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.*, c.nom as client_nom, c.societe, p.nom as plan_nom, p.prix_mensuel
        FROM abonnements a
        JOIN clients c ON a.client_id = c.id
        JOIN plans p ON a.plan_id = p.id
        ORDER BY a.date_debut DESC
    ''')
    abonnements = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(abonnements)

@app.route('/api/factures', methods=['GET'])
def get_factures():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT f.*, c.nom as client_nom, c.societe
        FROM factures f
        JOIN clients c ON f.client_id = c.id
        ORDER BY f.date_emission DESC
    ''')
    factures = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(factures)

@app.route('/api/factures/generer', methods=['POST'])
def generer_factures():
    conn = get_db()
    cursor = conn.cursor()

    # Obtenir tous les abonnements actifs
    cursor.execute('''
        SELECT a.id, a.client_id, a.plan_id, p.prix_mensuel
        FROM abonnements a
        JOIN plans p ON a.plan_id = p.id
        WHERE a.statut = 'actif'
    ''')
    abonnements = cursor.fetchall()

    factures_generees = 0
    date_emission = datetime.now().strftime('%Y-%m-%d')
    date_echeance = (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')

    for abo in abonnements:
        abo_id, client_id, plan_id, prix = abo
        numero_facture = f"FAC-{datetime.now().year}-{abo_id:03d}-{datetime.now().month:02d}"

        # Vérifier si la facture n'existe pas déjà
        cursor.execute('SELECT id FROM factures WHERE numero_facture = ?', (numero_facture,))
        if cursor.fetchone() is None:
            montant_ht = prix
            tva = montant_ht * 0.20
            montant_ttc = montant_ht + tva

            cursor.execute('''
                INSERT INTO factures (client_id, abonnement_id, numero_facture, date_emission,
                                    date_echeance, montant_ht, tva, montant_ttc, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'en_attente')
            ''', (client_id, abo_id, numero_facture, date_emission, date_echeance,
                  montant_ht, tva, montant_ttc))
            factures_generees += 1

    conn.commit()
    conn.close()
    return jsonify({'message': f'{factures_generees} factures générées avec succès'})

@app.route('/api/paiements', methods=['GET'])
def get_paiements():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.*, f.numero_facture, c.nom as client_nom
        FROM paiements p
        JOIN factures f ON p.facture_id = f.id
        JOIN clients c ON f.client_id = c.id
        ORDER BY p.date_paiement DESC
    ''')
    paiements = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(paiements)

@app.route('/api/paiements', methods=['POST'])
def create_paiement():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()

    # Enregistrer le paiement
    cursor.execute('''
        INSERT INTO paiements (facture_id, date_paiement, montant, methode, reference_transaction, statut)
        VALUES (?, ?, ?, ?, ?, 'complete')
    ''', (data['facture_id'], data['date_paiement'], data['montant'], 
          data['methode'], data.get('reference_transaction', '')))

    # Mettre à jour le statut de la facture
    cursor.execute('UPDATE factures SET statut = ? WHERE id = ?', ('payee', data['facture_id']))

    conn.commit()
    conn.close()
    return jsonify({'message': 'Paiement enregistré avec succès'}), 201

# Initialiser la base de données au démarrage
with app.app_context():
    init_db()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
