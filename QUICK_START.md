# Guide de Démarrage Rapide

## Installation Rapide

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Configurer Django
cd student_management
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# 3. Lancer le serveur
python manage.py runserver
```

## Exécuter l'Analyse ML

```bash
# Option 1: Script Python
python ml_analysis_complete.py

# Option 2: Notebook Jupyter
jupyter notebook student_performance_analysis.ipynb
```

## Accès au Système

- **URL**: http://127.0.0.1:8000
- **Admin**: Utilisez le superutilisateur créé
- **Étudiant**: Créez via "Gestion des Étudiants" (admin)

## Fonctionnalités Principales

### Admin
- Dashboard avec statistiques
- Visualisation des algorithmes ML
- Gestion des créneaux
- Gestion des étudiants

### Étudiant
- Dashboard personnel
- Visualisation des scores
- Consultation des créneaux
- Historique de présence

## Algorithmes ML

✅ **Régression**: Linear, Polynomial, Lasso, Random Forest, XGBoost  
✅ **Classification**: KNN, Decision Tree, Random Forest, XGBoost, SVM  
✅ **Clustering**: KMeans, DBSCAN  
✅ **Techniques**: PCA, Feature Engineering, Normalisation, Encodage

## Métriques

- RMSE, RSE, R² (Régression)
- Accuracy, Recall, F1 Score (Classification)


