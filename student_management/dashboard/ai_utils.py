"""
Utilitaires pour les fonctionnalités d'IA
Analyse émotionnelle, chatbot, prédictions, etc.
"""
import re
import json
from datetime import datetime, timedelta
from django.db.models import Avg, Count, Q
from .models import Student, ExamScore, Attendance, StudyHours, PomodoroSession


def analyze_emotion_from_text(text):
    """
    Analyse émotionnelle basée sur des mots-clés
    (Version simple - peut être remplacée par une API ML plus avancée)
    """
    text_lower = text.lower()
    
    # Dictionnaires de mots-clés pour différentes émotions
    stress_keywords = ['stress', 'anxiété', 'anxieux', 'panique', 'paniqué', 'inquiet', 'inquiète', 
                      'nerveux', 'nerveuse', 'pression', 'débordé', 'débordée', 'perdu', 'perdue',
                      'ne comprends pas', 'ne comprends rien', 'difficile', 'impossible']
    
    procrastination_keywords = ['remettre', 'remis', 'demain', 'plus tard', 'pas le temps',
                                'paresse', 'paresseux', 'paresseuse', 'retard', 'en retard',
                                'reporté', 'reportée', 'éviter', 'évite']
    
    low_confidence_keywords = ['pas capable', 'incapable', 'nul', 'nulle', 'mauvais', 'mauvaise',
                               'raté', 'ratée', 'échec', 'échouer', 'échoue', 'désespéré',
                               'désespérée', 'abandon', 'abandonner']
    
    motivation_keywords = ['motivé', 'motivée', 'prêt', 'prête', 'confiant', 'confiante',
                          'excitant', 'excitante', 'enthousiaste', 'déterminé', 'déterminée',
                          'objectif', 'réussir', 'réussite']
    
    # Calcul des scores
    stress_score = sum(1 for keyword in stress_keywords if keyword in text_lower)
    procrastination_score = sum(1 for keyword in procrastination_keywords if keyword in text_lower)
    low_confidence_score = sum(1 for keyword in low_confidence_keywords if keyword in text_lower)
    motivation_score = sum(1 for keyword in motivation_keywords if keyword in text_lower)
    
    # Normalisation (0-100)
    total_words = len(text.split())
    if total_words > 0:
        stress_score = min(100, (stress_score / total_words) * 100 * 10)
        procrastination_score = min(100, (procrastination_score / total_words) * 100 * 10)
        low_confidence_score = min(100, (low_confidence_score / total_words) * 100 * 10)
        motivation_score = min(100, (motivation_score / total_words) * 100 * 10)
    
    emotions = {
        'stress': round(stress_score, 1),
        'procrastination': round(procrastination_score, 1),
        'low_confidence': round(low_confidence_score, 1),
        'motivation': round(motivation_score, 1)
    }
    
    # Calcul du sentiment global (-1 à 1)
    positive = motivation_score
    negative = stress_score + procrastination_score + low_confidence_score
    if positive + negative > 0:
        sentiment_score = (positive - negative) / (positive + negative)
    else:
        sentiment_score = 0
    
    # Détection des problèmes
    issues = []
    if stress_score > 50:
        issues.append('stress_élevé')
    if procrastination_score > 50:
        issues.append('procrastination')
    if low_confidence_score > 50:
        issues.append('confiance_faible')
    if motivation_score < 30:
        issues.append('motivation_faible')
    
    return {
        'emotions': emotions,
        'sentiment_score': round(sentiment_score, 2),
        'issues': issues
    }


def generate_ai_coach_response(analysis_result, student):
    """
    Génère une réponse de coach IA basée sur l'analyse émotionnelle
    """
    emotions = analysis_result['emotions']
    issues = analysis_result['issues']
    
    response_parts = []
    
    # Salutation personnalisée
    response_parts.append(f"Bonjour {student.user.get_full_name() or student.user.username}! 👋")
    response_parts.append("")
    
    # Analyse des émotions détectées
    if emotions['stress'] > 50:
        response_parts.append("🔴 Je détecte un niveau de stress élevé. C'est normal de se sentir dépassé parfois.")
        response_parts.append("💡 Conseil: Essayez la technique Pomodoro (25 min de travail, 5 min de pause).")
    
    if emotions['procrastination'] > 50:
        response_parts.append("⏰ Je remarque des signes de procrastination.")
        response_parts.append("💡 Conseil: Commencez par une petite tâche de 5 minutes. L'élan viendra!")
    
    if emotions['low_confidence'] > 50:
        response_parts.append("💪 Votre confiance semble fragile en ce moment.")
        response_parts.append("💡 Conseil: Rappelez-vous vos réussites passées. Vous avez déjà surmonté des défis!")
    
    if emotions['motivation'] < 30:
        response_parts.append("🌟 Votre motivation semble faible.")
        response_parts.append("💡 Conseil: Fixez-vous un petit objectif réalisable aujourd'hui. Chaque pas compte!")
    
    # Message général si pas de problème spécifique
    if not issues:
        response_parts.append("✅ Votre état émotionnel semble équilibré. Continuez ainsi!")
    
    response_parts.append("")
    response_parts.append("📚 N'hésitez pas à utiliser nos outils: Pomodoro, Objectifs, et Recommandations.")
    
    return "\n".join(response_parts)


def generate_action_plan(analysis_result, student):
    """
    Génère un plan d'action personnalisé
    """
    issues = analysis_result['issues']
    plan = {
        'immediate': [],
        'short_term': [],
        'resources': []
    }
    
    if 'stress_élevé' in issues:
        plan['immediate'].append("Faire une pause de 10 minutes avec respiration profonde")
        plan['short_term'].append("Utiliser le timer Pomodoro pour gérer le temps")
        plan['resources'].append("Voir la page Pomodoro pour commencer")
    
    if 'procrastination' in issues:
        plan['immediate'].append("Choisir UNE petite tâche à faire maintenant (5 minutes)")
        plan['short_term'].append("Créer un objectif d'étude avec deadline")
        plan['resources'].append("Utiliser la fonction Objectifs pour planifier")
    
    if 'confiance_faible' in issues:
        plan['immediate'].append("Réviser un sujet que vous maîtrisez déjà")
        plan['short_term'].append("Consulter vos meilleurs scores pour vous rappeler vos capacités")
        plan['resources'].append("Voir la page Scores pour vos réussites")
    
    if 'motivation_faible' in issues:
        plan['immediate'].append("Définir un objectif simple pour aujourd'hui")
        plan['short_term'].append("Consulter vos recommandations personnalisées")
        plan['resources'].append("Voir la page Recommandations")
    
    return plan


def classify_student(student):
    """
    Classification automatique de l'étudiant (Performant, Fragile, Haut Risque)
    """
    # Calcul des métriques
    exam_scores = ExamScore.objects.filter(student=student)
    avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    attendances = Attendance.objects.filter(student=student)
    attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100) if attendances.exists() else 0
    
    study_hours = StudyHours.objects.filter(student=student)
    total_study_hours = sum([s.hours for s in study_hours]) if study_hours.exists() else 0
    
    recent_scores = exam_scores[:5]
    if len(recent_scores) >= 2:
        recent_avg = sum([s.final_score for s in recent_scores]) / len(recent_scores)
        trend = recent_avg - avg_score
    else:
        trend = 0
    
    # Calcul du score de risque
    risk_score = 0
    
    if avg_score < 60:
        risk_score += 40
    elif avg_score < 70:
        risk_score += 20
    
    if attendance_rate < 70:
        risk_score += 30
    elif attendance_rate < 80:
        risk_score += 15
    
    if total_study_hours < 5:
        risk_score += 20
    
    if trend < -10:
        risk_score += 10
    
    # Classification
    if risk_score >= 60:
        category = 'high_risk'
    elif risk_score >= 30:
        category = 'fragile'
    else:
        category = 'performer'
    
    # Explication
    explanation_parts = []
    key_factors = {}
    
    if avg_score < 70:
        explanation_parts.append(f"Score moyen faible ({avg_score:.1f}%)")
        key_factors['score_moyen'] = avg_score
    
    if attendance_rate < 80:
        explanation_parts.append(f"Taux de présence insuffisant ({attendance_rate:.1f}%)")
        key_factors['taux_presence'] = attendance_rate
    
    if total_study_hours < 5:
        explanation_parts.append(f"Temps d'étude très faible ({total_study_hours:.1f}h)")
        key_factors['heures_etude'] = total_study_hours
    
    if trend < -10:
        explanation_parts.append(f"Baisse significative des notes ({trend:.1f}%)")
        key_factors['tendance'] = trend
    
    if not explanation_parts:
        explanation_parts.append("Performance dans la moyenne")
    
    explanation = "Cet étudiant est classé à risque à cause de: " + ", ".join(explanation_parts)
    
    confidence = min(95, 50 + (exam_scores.count() * 2) + (attendances.count() * 0.5))
    
    return {
        'category': category,
        'risk_score': round(risk_score, 1),
        'explanation': explanation,
        'key_factors': key_factors,
        'confidence': round(confidence, 1)
    }


def predict_absenteeism(student=None, days_ahead=7):
    """
    Prédit l'absentéisme pour un étudiant ou pour le groupe
    """
    predictions = []
    
    if student:
        # Prédiction pour un étudiant spécifique
        recent_attendance = Attendance.objects.filter(
            student=student
        ).order_by('-date')[:30]
        
        if recent_attendance.exists():
            absence_rate = (recent_attendance.filter(present=False).count() / recent_attendance.count()) * 100
            
            # Prédiction pour les prochains jours
            for i in range(1, days_ahead + 1):
                predicted_date = datetime.now().date() + timedelta(days=i)
                
                # Probabilité basée sur l'historique
                base_probability = absence_rate
                
                # Ajustements (ex: lundi souvent plus d'absences)
                weekday = predicted_date.weekday()
                if weekday == 0:  # Lundi
                    base_probability += 10
                
                probability = min(95, base_probability)
                
                predictions.append({
                    'student': student,
                    'date': predicted_date,
                    'probability': round(probability, 1),
                    'factors': {
                        'historique_absence': round(absence_rate, 1),
                        'jour_semaine': predicted_date.strftime('%A')
                    }
                })
    else:
        # Prédiction pour le groupe
        all_students = Student.objects.all()
        for student_obj in all_students:
            recent_attendance = Attendance.objects.filter(
                student=student_obj
            ).order_by('-date')[:30]
            
            if recent_attendance.exists():
                absence_rate = (recent_attendance.filter(present=False).count() / recent_attendance.count()) * 100
                
                if absence_rate > 20:  # Seulement les étudiants à risque
                    for i in range(1, days_ahead + 1):
                        predicted_date = datetime.now().date() + timedelta(days=i)
                        weekday = predicted_date.weekday()
                        base_probability = absence_rate
                        if weekday == 0:
                            base_probability += 10
                        
                        probability = min(95, base_probability)
                        
                        predictions.append({
                            'student': student_obj,
                            'date': predicted_date,
                            'probability': round(probability, 1),
                            'factors': {
                                'historique_absence': round(absence_rate, 1),
                                'jour_semaine': predicted_date.strftime('%A')
                            }
                        })
    
    return predictions


def generate_intervention_suggestions(student):
    """
    Génère des suggestions d'interventions pour un étudiant
    """
    suggestions = []
    classification = classify_student(student)
    
    if classification['category'] == 'high_risk':
        # Appel aux parents
        suggestions.append({
            'type': 'parent_call',
            'priority': 'urgent',
            'reason': f"Étudiant à haut risque (score: {classification['risk_score']}%). Intervention parentale recommandée.",
            'suggested_date': datetime.now().date() + timedelta(days=1)
        })
        
        # Rencontre avec conseiller
        suggestions.append({
            'type': 'counselor_meeting',
            'priority': 'high',
            'reason': "Nécessite un suivi personnalisé avec un conseiller.",
            'suggested_date': datetime.now().date() + timedelta(days=3)
        })
    
    if classification['category'] in ['fragile', 'high_risk']:
        # Séance de soutien
        suggestions.append({
            'type': 'support_session',
            'priority': 'high',
            'reason': "Bénéficierait d'un soutien académique supplémentaire.",
            'suggested_date': datetime.now().date() + timedelta(days=2)
        })
        
        # Plan de révision
        suggestions.append({
            'type': 'revision_plan',
            'priority': 'medium',
            'reason': "Un plan de révision personnalisé pourrait améliorer les performances.",
            'suggested_date': None
        })
    
    # Vérifier les scores faibles
    exam_scores = ExamScore.objects.filter(student=student)
    if exam_scores.exists():
        avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
        if avg_score < 60:
            suggestions.append({
                'type': 'study_group',
                'priority': 'medium',
                'reason': "Scores faibles - bénéficierait d'un groupe d'étude.",
                'suggested_date': datetime.now().date() + timedelta(days=5)
            })
    
    return suggestions


def generate_ai_alerts():
    """
    Génère des alertes automatiques pour l'admin
    """
    alerts = []
    
    # Alerte: Risque d'échec
    students_at_risk = []
    all_students = Student.objects.all()
    
    for student in all_students:
        exam_scores = ExamScore.objects.filter(student=student)
        if exam_scores.exists():
            avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
            if avg_score < 60:
                students_at_risk.append(student)
    
    if students_at_risk:
        count = len(students_at_risk)
        alerts.append({
            'type': 'failure_risk',
            'severity': 'high' if count > 10 else 'medium',
            'title': f"{count} étudiant(s) risquent d'échouer",
            'message': f"{count} étudiant(s) ont une moyenne inférieure à 60%.",
            'students': students_at_risk
        })
    
    # Alerte: Baisse de performance
    students_with_drop = []
    for student in all_students:
        exam_scores = ExamScore.objects.filter(student=student).order_by('-date_created')
        if len(exam_scores) >= 3:
            recent = exam_scores[:3]
            older = exam_scores[3:6]
            if older.exists():
                recent_avg = sum([s.final_score for s in recent]) / len(recent)
                older_avg = sum([s.final_score for s in older]) / len(older)
                if recent_avg < older_avg - 15:  # Baisse de 15 points
                    students_with_drop.append(student)
    
    if students_with_drop:
        count = len(students_with_drop)
        alerts.append({
            'type': 'performance_drop',
            'severity': 'medium',
            'title': f"Baisse de performance détectée",
            'message': f"{count} étudiant(s) montrent une baisse significative de performance.",
            'students': students_with_drop
        })
    
    # Alerte: Risque de décrochage
    dropout_risk_students = []
    for student in all_students:
        attendances = Attendance.objects.filter(student=student)
        if attendances.exists():
            attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100)
            exam_scores = ExamScore.objects.filter(student=student)
            if exam_scores.exists():
                avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
                if attendance_rate < 60 and avg_score < 50:
                    dropout_risk_students.append(student)
    
    if dropout_risk_students:
        count = len(dropout_risk_students)
        alerts.append({
            'type': 'dropout_risk',
            'severity': 'high',
            'title': f"{count} étudiant(s) montrent des signes de décrochage",
            'message': f"{count} étudiant(s) combinent faible présence et faibles scores.",
            'students': dropout_risk_students
        })
    
    return alerts


def advanced_performance_prediction(student):
    """
    Prédiction avancée avec risques de décrochage et matières à risque
    """
    exam_scores = ExamScore.objects.filter(student=student)
    attendances = Attendance.objects.filter(student=student)
    study_hours = StudyHours.objects.filter(student=student)
    
    # Prédiction de score
    if exam_scores.exists():
        avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
        recent_scores = exam_scores[:5]
        if recent_scores:
            recent_avg = sum([s.final_score for s in recent_scores]) / len(recent_scores)
            trend = recent_avg - avg_score
            predicted_score = recent_avg + (trend * 0.3)
        else:
            predicted_score = avg_score
    else:
        predicted_score = 70  # Score par défaut
    
    predicted_score = max(0, min(100, predicted_score))
    
    # Calcul du risque de décrochage
    dropout_risk = 0
    if exam_scores.exists():
        avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
        if avg_score < 50:
            dropout_risk += 40
        elif avg_score < 60:
            dropout_risk += 20
    
    if attendances.exists():
        attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100)
        if attendance_rate < 60:
            dropout_risk += 40
        elif attendance_rate < 70:
            dropout_risk += 20
    
    dropout_risk = min(95, dropout_risk)
    
    # Matières à risque
    failure_risk_subjects = {}
    if exam_scores.exists():
        for score in exam_scores:
            if score.final_score < 60:
                if score.exam_name not in failure_risk_subjects:
                    failure_risk_subjects[score.exam_name] = []
                failure_risk_subjects[score.exam_name].append(score.final_score)
        
        # Calculer la moyenne par matière
        for subject in failure_risk_subjects:
            avg = sum(failure_risk_subjects[subject]) / len(failure_risk_subjects[subject])
            failure_risk_subjects[subject] = round(avg, 1)
    
    # Recommandations
    recommendations = []
    if predicted_score < 70:
        recommendations.append("Augmenter le temps d'étude hebdomadaire")
    if dropout_risk > 50:
        recommendations.append("Intervention urgente recommandée")
    if failure_risk_subjects:
        recommendations.append(f"Se concentrer sur: {', '.join(list(failure_risk_subjects.keys())[:3])}")
    
    confidence = min(95, 60 + (exam_scores.count() * 2))
    
    return {
        'predicted_exam_score': round(predicted_score, 1),
        'dropout_risk': round(dropout_risk, 1),
        'failure_risk_subjects': failure_risk_subjects,
        'confidence': round(confidence, 1),
        'recommendations': recommendations
    }


def chatbot_response(user_message, student=None, subject=""):
    """
    Réponse du chatbot éducatif (version simple)
    """
    message_lower = user_message.lower()
    
    # Détection du type de demande
    if any(word in message_lower for word in ['explique', 'expliquer', 'comprendre', 'comprends pas']):
        # Explication demandée
        response = f"Je vais vous expliquer {subject or 'ce sujet'} de manière simple.\n\n"
        response += "Voici les points clés à retenir:\n"
        response += "1. Commencez par comprendre les bases\n"
        response += "2. Pratiquez avec des exercices\n"
        response += "3. Revoyez régulièrement\n\n"
        response += "Souhaitez-vous que je crée un quiz pour tester votre compréhension?"
        return {
            'response': response,
            'type': 'explanation',
            'subject': subject
        }
    
    elif any(word in message_lower for word in ['quiz', 'test', 'exercice', 'question']):
        # Quiz demandé
        response = f"Parfait! Voici un quiz rapide sur {subject or 'votre matière'}:\n\n"
        response += "Question 1: [Question à générer]\n"
        response += "Question 2: [Question à générer]\n"
        response += "Question 3: [Question à générer]\n\n"
        response += "Répondez et je vous donnerai les corrections!"
        return {
            'response': response,
            'type': 'quiz',
            'subject': subject
        }
    
    elif any(word in message_lower for word in ['fiche', 'résumé', 'résume', 'synthèse']):
        # Fiche de révision
        response = f"Voici une fiche de révision pour {subject or 'votre matière'}:\n\n"
        response += "📝 Points essentiels:\n"
        response += "- Point clé 1\n"
        response += "- Point clé 2\n"
        response += "- Point clé 3\n\n"
        response += "💡 Astuces:\n"
        response += "- Astuce 1\n"
        response += "- Astuce 2"
        return {
            'response': response,
            'type': 'summary',
            'subject': subject
        }
    
    else:
        # Réponse générale
        response = "Bonjour! Je suis votre assistant éducatif. Je peux:\n"
        response += "📚 Expliquer des leçons\n"
        response += "❓ Créer des quiz\n"
        response += "📝 Générer des fiches de révision\n"
        response += "💡 Donner des exemples\n\n"
        response += "Que souhaitez-vous faire aujourd'hui?"
        return {
            'response': response,
            'type': 'question',
            'subject': subject
        }





