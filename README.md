# Système d'Analyse des Performances Étudiantes

Projet complet d'analyse de données et machine learning pour l'évaluation des performances étudiantes avec interface Django.

## Fonctionnalités

### Analyse ML (Jupyter Notebook)
- **EDA** : Analyse exploratoire complète
- **Feature Engineering** : Création de nouvelles features
- **Nettoyage** : Gestion des outliers et valeurs manquantes
- **Encodage** : Label Encoding et One-Hot Encoding
- **Normalisation/Standardisation** : MinMaxScaler et StandardScaler
- **PCA** : Réduction de dimensionnalité
- **Clustering** : KMeans et DBSCAN
- **Modèles de Régression** : Linear, Polynomial, Lasso, Random Forest, XGBoost
- **Modèles de Classification** : KNN, Decision Tree, Random Forest, XGBoost, SVM
- **Métriques** : RMSE, RSE, R², Accuracy, Recall, F1 Score

### Interface Django
- **Admin** : Dashboard avec visualisations, gestion des algorithmes, création de créneaux
- **Étudiant** : Visualisation des scores, créneaux, et présence

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

1. **Notebook ML** :
```bash
jupyter notebook student_performance_analysis.ipynb
```

2. **Django** :
```bash
cd student_management
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Structure du Projet

```
student_performance_project/
├── student_performance_analysis.ipynb  # Notebook ML complet
├── student_management/                  # Projet Django
│   ├── manage.py
│   ├── student_management/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── dashboard/
│       ├── models.py
│       ├── views.py
│       ├── urls.py
│       └── templates/
├── models/                              # Modèles ML sauvegardés
├── data/                                # Données
└── requirements.txt
```


