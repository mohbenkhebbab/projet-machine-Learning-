# Guide d'Installation et d'Utilisation

## Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Git (optionnel)

## Installation

### 1. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 2. Configuration Django

```bash
cd student_management
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 3. Créer les dossiers nécessaires

```bash
mkdir models data static media
```

### 4. Exécuter l'analyse ML

```bash
# Option 1: Exécuter le script Python
python ml_analysis_complete.py

# Option 2: Ouvrir le notebook Jupyter
jupyter notebook student_performance_analysis.ipynb
```

## Utilisation

### Lancer le serveur Django

```bash
cd student_management
python manage.py runserver
```

Accédez à: http://127.0.0.1:8000

### Créer des utilisateurs

#### Admin
1. Utilisez le superutilisateur créé avec `createsuperuser`
2. Connectez-vous avec ces identifiants
3. Accédez au dashboard admin

#### Étudiant
1. En tant qu'admin, allez dans "Gestion des Étudiants"
2. Créez un nouvel étudiant (cela crée automatiquement un compte utilisateur)
3. L'étudiant peut se connecter avec son username et mot de passe

## Fonctionnalités

### Pour l'Admin

1. **Dashboard Admin** (`/admin/dashboard/`)
   - Vue d'ensemble des statistiques
   - Graphiques de performance
   - Top étudiants

2. **Visualisation des Algorithmes** (`/admin/algorithms/`)
   - Résultats des modèles de régression
   - Résultats des modèles de classification
   - Métriques (RMSE, R², Accuracy, F1, Recall)

3. **Gestion des Créneaux** (`/admin/schedules/`)
   - Créer des créneaux pour chaque étudiant
   - Voir tous les créneaux créés

4. **Gestion des Étudiants** (`/admin/students/`)
   - Créer de nouveaux étudiants
   - Voir la liste des étudiants
   - Ajouter des scores d'examens

### Pour l'Étudiant

1. **Dashboard Étudiant** (`/student/dashboard/`)
   - Vue d'ensemble personnelle
   - Statistiques (score moyen, présence, etc.)

2. **Mes Scores** (`/student/scores/`)
   - Historique complet des scores
   - Graphique d'évolution

3. **Mes Créneaux** (`/student/schedules/`)
   - Voir tous les créneaux assignés

4. **Ma Présence** (`/student/attendance/`)
   - Historique de présence
   - Statistiques (taux de présence)

## Algorithmes ML Implémentés

### Régression
- Régression Linéaire
- Régression Polynomiale
- Lasso Regression
- Random Forest Regressor
- XGBoost Regressor

### Classification
- KNN (K-Nearest Neighbors)
- Decision Tree
- Random Forest Classifier
- XGBoost Classifier
- SVM (Support Vector Machine)

### Clustering
- KMeans
- DBSCAN

### Techniques
- PCA (Principal Component Analysis)
- Feature Engineering
- Normalisation/Standardisation
- Encodage (Label, One-Hot)
- Nettoyage de données

## Métriques Utilisées

- **RMSE** (Root Mean Squared Error)
- **RSE** (Relative Squared Error)
- **R²** (Coefficient of Determination)
- **Accuracy**
- **Recall**
- **F1 Score**

## Structure du Projet

```
student_performance_project/
├── student_performance_analysis.ipynb  # Notebook Jupyter
├── ml_analysis_complete.py             # Script ML complet
├── requirements.txt                    # Dépendances
├── README.md                           # Documentation
├── INSTALLATION.md                     # Ce fichier
├── models/                             # Modèles ML sauvegardés
├── data/                               # Données
└── student_management/                 # Projet Django
    ├── manage.py
    ├── student_management/
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    └── dashboard/
        ├── models.py
        ├── views.py
        ├── urls.py
        ├── admin.py
        ├── forms.py
        └── templates/
```

## Dépannage

### Erreur: ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Erreur: Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Erreur: Static files
```bash
python manage.py collectstatic
```

## Support

Pour toute question ou problème, consultez la documentation Django et scikit-learn.


