# Guide d'Utilisation - Système de Gestion des Performances Étudiantes

## 📋 Table des Matières
1. [Connexion Admin](#connexion-admin)
2. [Visualisation des Modèles ML (Admin)](#visualisation-des-modèles-ml-admin)
3. [Créer un Étudiant](#créer-un-étudiant)
4. [Connexion Étudiant](#connexion-étudiant)
5. [Fonctionnalités Étudiant](#fonctionnalités-étudiant)

---

## 🔐 Connexion Admin

### Étape 1 : Accéder à la page de connexion
- URL : http://127.0.0.1:8000/login/
- Ou : http://127.0.0.1:8000/ (redirige vers login si non connecté)

### Étape 2 : Se connecter
- **Username** : `xnamoussa` (ou votre superutilisateur)
- **Password** : (le mot de passe que vous avez créé)

### Étape 3 : Accéder au Dashboard Admin
Après connexion, vous serez automatiquement redirigé vers :
- **URL** : http://127.0.0.1:8000/admin/dashboard/

---

## 🤖 Visualisation des Modèles ML (Admin)

### Accès
1. Connectez-vous en tant qu'admin
2. Cliquez sur **"Algorithmes ML"** dans le menu de navigation
3. Ou accédez directement : http://127.0.0.1:8000/admin/algorithms/

### Ce que vous verrez :

#### 1. **Modèles de Régression**
- **Linear Regression** : Régression linéaire simple
- **Polynomial Regression** : Régression polynomiale (degré 2)
- **Lasso Regression** : Régression avec régularisation L1
- **Random Forest Regressor** : Forêt aléatoire pour régression
- **XGBoost Regressor** : Gradient boosting optimisé

**Métriques affichées** :
- **RMSE** (Root Mean Squared Error) : Erreur quadratique moyenne
- **RSE** (Relative Squared Error) : Erreur relative
- **R²** (Coefficient of Determination) : Qualité de prédiction (0-1)

#### 2. **Modèles de Classification**
- **KNN** : K-Nearest Neighbors
- **Decision Tree** : Arbre de décision
- **Random Forest Classifier** : Forêt aléatoire pour classification
- **XGBoost Classifier** : Gradient boosting pour classification
- **SVM** : Support Vector Machine

**Métriques affichées** :
- **Accuracy** : Précision globale
- **F1 Score** : Moyenne harmonique de précision et rappel
- **Recall** : Taux de rappel

#### 3. **Graphiques Interactifs**
- Graphiques en barres pour comparer les performances
- Tableaux détaillés avec toutes les métriques

### Pour charger les vrais résultats ML :
1. Exécutez le script ML : `python ml_analysis_complete.py`
2. Les modèles seront sauvegardés dans le dossier `models/`
3. Les résultats seront automatiquement chargés dans l'interface

---

## 👨‍🎓 Créer un Étudiant

### Méthode 1 : Via l'Interface Web (Recommandé)

1. **Connectez-vous en tant qu'admin**
2. **Allez dans "Gestion des Étudiants"** : http://127.0.0.1:8000/admin/students/
3. **Remplissez le formulaire** :
   - **ID Étudiant** : Ex. `STU001`
   - **Username** : Nom d'utilisateur pour la connexion
   - **Prénom** : Prénom de l'étudiant
   - **Nom** : Nom de l'étudiant
   - **Email** : Email de l'étudiant
   - **Mot de passe** : Mot de passe pour la connexion
   - **Confirmation mot de passe** : Répétez le mot de passe
   - **Âge** : Âge de l'étudiant
   - **Genre** : M ou F
   - **GPA Précédent** : (optionnel) GPA précédent
4. **Cliquez sur "Créer l'Étudiant"**

### Méthode 2 : Via l'Admin Django

1. **Accédez à** : http://127.0.0.1:8000/admin/
2. **Allez dans "Students"** sous "DASHBOARD"
3. **Cliquez sur "Add Student"**
4. **Remplissez les informations** :
   - Créez d'abord un User (utilisateur)
   - Puis créez le profil Student lié à cet utilisateur

---

## 🔑 Connexion Étudiant

### Étape 1 : Obtenir les identifiants
L'étudiant doit recevoir de l'admin :
- **Username** : Le nom d'utilisateur créé
- **Password** : Le mot de passe défini

### Étape 2 : Se connecter
1. **Accédez à** : http://127.0.0.1:8000/login/
2. **Entrez** :
   - Username : (celui créé par l'admin)
   - Password : (le mot de passe défini)
3. **Cliquez sur "Se connecter"**

### Étape 3 : Accès au Dashboard Étudiant
Après connexion, l'étudiant est automatiquement redirigé vers :
- **URL** : http://127.0.0.1:8000/student/dashboard/

---

## 📊 Fonctionnalités Étudiant

### 1. Dashboard Étudiant
**URL** : http://127.0.0.1:8000/student/dashboard/

**Affiche** :
- **Score Moyen** : Moyenne de tous les examens
- **Taux de Présence** : Pourcentage de présence
- **Nombre de Créneaux** : Créneaux programmés
- **Heures d'Étude** : Total des heures d'étude
- **Scores Récents** : 5 derniers examens
- **Présence Récente** : 5 dernières présences
- **Créneaux à Venir** : Liste des créneaux programmés

### 2. Mes Scores
**URL** : http://127.0.0.1:8000/student/scores/

**Affiche** :
- **Historique complet** de tous les examens
- **Détails** : Assignment, Midterm, Project, Participation, Score Final
- **Graphique d'évolution** : Évolution des scores dans le temps
- **Codes couleur** :
  - 🟢 Vert : Score ≥ 80 (Excellent)
  - 🔵 Bleu : Score ≥ 70 (Bien)
  - 🟡 Jaune : Score ≥ 60 (Passable)
  - 🔴 Rouge : Score < 60 (Échec)

### 3. Mes Créneaux
**URL** : http://127.0.0.1:8000/student/schedules/

**Affiche** :
- **Tous les créneaux** assignés par l'admin
- **Détails** : Titre, Description, Date de début, Date de fin, Lieu
- **Tri** : Par date de début (plus proche en premier)

### 4. Ma Présence
**URL** : http://127.0.0.1:8000/student/attendance/

**Affiche** :
- **Statistiques** :
  - Nombre de présences
  - Nombre d'absences
  - Taux de présence (%)
- **Historique complet** : Toutes les dates avec statut (Présent/Absent)
- **Notes** : Notes ajoutées par l'admin

---

## 🎯 Résumé des URLs

### Admin
- **Login** : http://127.0.0.1:8000/login/
- **Dashboard Admin** : http://127.0.0.1:8000/admin/dashboard/
- **Algorithmes ML** : http://127.0.0.1:8000/admin/algorithms/
- **Gestion Créneaux** : http://127.0.0.1:8000/admin/schedules/
- **Gestion Étudiants** : http://127.0.0.1:8000/admin/students/
- **Admin Django** : http://127.0.0.1:8000/admin/

### Étudiant
- **Login** : http://127.0.0.1:8000/login/
- **Dashboard Étudiant** : http://127.0.0.1:8000/student/dashboard/
- **Mes Scores** : http://127.0.0.1:8000/student/scores/
- **Mes Créneaux** : http://127.0.0.1:8000/student/schedules/
- **Ma Présence** : http://127.0.0.1:8000/student/attendance/

---

## ⚠️ Notes Importantes

1. **Les étudiants ne peuvent pas créer leur propre compte** - Seul l'admin peut créer des étudiants
2. **Les étudiants ne peuvent pas modifier leurs scores** - Seul l'admin peut ajouter/modifier les scores
3. **Les créneaux sont créés par l'admin** - Les étudiants ne peuvent que les consulter
4. **La présence est enregistrée par l'admin** - Les étudiants peuvent seulement la consulter

---

## 🚀 Pour Exécuter l'Analyse ML

Pour voir les vrais résultats des modèles ML dans l'interface :

```bash
cd C:\Users\MSI\student_performance_project
python ml_analysis_complete.py
```

Cela va :
1. Générer les données
2. Entraîner tous les modèles
3. Sauvegarder les modèles dans `models/`
4. Sauvegarder les résultats dans `models/results.json`

Ensuite, dans l'interface admin, les résultats réels seront affichés !

---

## 📞 Support

Si vous avez des questions ou des problèmes :
1. Vérifiez que les migrations sont appliquées : `python manage.py migrate`
2. Vérifiez que le serveur est lancé : `python manage.py runserver`
3. Vérifiez les logs dans le terminal pour les erreurs


