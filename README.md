# SmartLogi – Delivery Management System

**SmartLogi** est une application web de gestion et de suivi des livraisons. Elle permet de centraliser la gestion des clients, des destinataires, des livreurs, des zones géographiques et des colis, tout en assurant le suivi des opérations de livraison.

Le projet repose sur une architecture modulaire avec une API REST développée en **FastAPI** et une interface utilisateur développée avec **React et TypeScript**.

## Objectifs du projet

- Centraliser la gestion des opérations de livraison.
- Faciliter l'affectation des colis aux livreurs et aux zones.
- Assurer le suivi du cycle de vie des colis.
- Conserver l'historique des opérations.
- Sécuriser l'accès selon les rôles des utilisateurs.
- Fournir une interface adaptée aux gestionnaires, livreurs et clients.

## Fonctionnalités principales

### Gestion des utilisateurs et authentification
- Authentification avec JWT.
- Gestion des rôles : Manager, Delivery et Client.
- Protection des routes selon les permissions.

### Gestion des clients et destinataires
- Création, consultation, modification et suppression des clients.
- Gestion des informations des destinataires.
- Association des clients à leurs colis.

### Gestion des livreurs et des zones
- Gestion des livreurs.
- Gestion des zones de livraison.
- Affectation des colis aux livreurs et aux zones.

### Gestion des colis
- Création et gestion des colis.
- Suivi du statut des livraisons.
- Consultation des informations des colis.
- Historique des changements de statut.

### Tableau de bord
- Interface dédiée à chaque rôle.
- Consultation des données selon les autorisations.

### Chatbot
- Interface conversationnelle pour accompagner les utilisateurs.

## Architecture du projet

Le projet utilise une architecture modulaire afin de séparer les responsabilités et faciliter la maintenance.

```text
smartlogi-delivery-management-system/
│
├── app/
│   ├── core/
│   ├── modules/
│   │   ├── auth/
│   │   ├── clients/
│   │   ├── destinataires/
│   │   ├── zones/
│   │   ├── livreurs/
│   │   ├── colis/
│   │   ├── historique/
│   │   └── chatbot/
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   └── package.json
│
├── alembic/
├── tests/
├── docker-compose.yml
├── Dockerfile
├── .env.example
├── .gitignore
└── README.md
```

## Technologies utilisées

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL
- Alembic
- JWT Authentication
- Pytest
- Ruff
- Mypy

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- Axios
- Lucide React

### DevOps et outils
- Docker
- Docker Compose
- Git
- GitHub
- Postman
- Swagger UI

## Installation et configuration

### 1. Cloner le dépôt

```bash
git clone https://github.com/miloud-RAFYA/smartlogi-delivery-management-system.git

cd smartlogi-delivery-management-system
```

### 2. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet à partir du modèle :

```bash
cp .env.example .env
```

Configurer les variables nécessaires dans `.env`, notamment :

- La connexion à PostgreSQL.
- La clé secrète JWT.
- Les paramètres de sécurité.
- Les clés API nécessaires aux services externes.

**Important :** ne jamais publier le fichier `.env` ni les clés API sur GitHub.

### 3. Lancer avec Docker

```bash
docker compose up --build -d
```

Consulter les logs :

```bash
docker compose logs -f
```

Appliquer les migrations :

```bash
docker compose exec api alembic upgrade head
```

### 4. Lancer le frontend en développement

```bash
cd frontend

npm install

npm run dev
```

## Accès à l'application

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

## Tests et qualité du code

### Backend

Exécuter les tests :

```bash
pytest
```

Vérifier le code avec Ruff :

```bash
ruff check .
```

Vérifier les types avec Mypy :

```bash
mypy app
```

### Frontend

Vérifier les types et construire l'application :

```bash
cd frontend

npm run build
```

## Gestion des rôles

| Rôle | Responsabilités |
|---|---|
| Manager | Gestion des opérations et des ressources logistiques |
| Delivery | Consultation et suivi des livraisons affectées |
| Client | Consultation et suivi de ses colis |

## API Documentation

L'API REST est documentée automatiquement avec Swagger UI grâce à FastAPI.

Après le démarrage du backend, accéder à :

http://localhost:8000/docs

Cette documentation permet de consulter les endpoints, les schémas de données et de tester les requêtes HTTP.

## Perspectives d'évolution

- Amélioration du suivi des livraisons en temps réel.
- Intégration de la géolocalisation.
- Optimisation des itinéraires de livraison.
- Amélioration des statistiques et des tableaux de bord.
- Renforcement de la couverture des tests automatisés.

## Auteur

**Miloud RAFYA**

Projet de développement Full Stack – SmartLogi Delivery Management System.

---

*SmartLogi – Simplifier, organiser et optimiser la gestion des livraisons.*