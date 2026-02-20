# 🚀 Gestion des Abonnements - Plateforme de Géolocalisation

Application web complète de gestion des paiements et abonnements clients.

## ⚡ Déploiement Rapide sur Railway

### Option 1 : Via GitHub (Recommandé)

1. **Uploadez tous ces fichiers sur GitHub**
   - Créez un nouveau repo sur github.com
   - Uploadez TOUS les fichiers de ce dossier (via interface web ou Git)

2. **Connectez Railway**
   - Allez sur [railway.app](https://railway.app)
   - Cliquez "New Project" → "Deploy from GitHub repo"
   - Sélectionnez votre repo
   - Railway déploie automatiquement ! ✅

3. **Générez votre URL**
   - Dans Railway : Settings → Networking → Generate Domain
   - Votre app sera accessible en ~2 minutes

### Option 2 : Via Railway CLI

```bash
# Installez Railway CLI
npm install -g @railway/cli

# Connectez-vous
railway login

# Déployez
railway init
railway up
```

## 🔐 Variables d'Environnement (Optionnel)

Dans Railway → Variables, ajoutez :
- `SECRET_KEY` : votre-cle-secrete-unique
- `DEBUG` : False

## 📦 Installation Locale

```bash
pip install -r requirements.txt
python app.py
```

Ouvrez http://localhost:5000

## ✨ Fonctionnalités

- ✅ Dashboard avec KPIs en temps réel
- ✅ Gestion des clients
- ✅ 3 plans d'abonnement (Basic 29€, Pro 79€, Enterprise 199€)
- ✅ Génération automatique de factures
- ✅ Suivi des paiements
- ✅ Données de démo pré-chargées (20 clients, 6 mois d'historique)

## 🛠️ Technologies

- Backend : Flask + SQLite
- Frontend : HTML/CSS/JavaScript + Chart.js
- Déploiement : Railway/Render/Docker

## 📞 Support

L'application fonctionne immédiatement sans configuration !
