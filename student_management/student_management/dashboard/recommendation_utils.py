"""
Utilitaires pour le système de recommandation style Netflix
KNN, Collaborative Filtering, Content-Based
"""
from django.db.models import Avg, Count, Q
from .models import Student, ExamScore, Exercise, Course, StudentExerciseAttempt, Subject


def calculate_student_similarity(student1, student2):
    """
    Calcule la similarité entre deux étudiants basée sur:
    - Scores dans les mêmes matières
    - Tentatives d'exercices similaires
    - Performance globale
    """
    # Scores dans les mêmes matières
    scores1 = ExamScore.objects.filter(student=student1)
    scores2 = ExamScore.objects.filter(student=student2)
    
    common_subjects = set()
    similarity_scores = []
    
    for score1 in scores1:
        for score2 in scores2:
            if score1.exam_name == score2.exam_name:
                common_subjects.add(score1.exam_name)
                # Similarité basée sur la différence de scores
                diff = abs(score1.final_score - score2.final_score)
                similarity = max(0, 100 - diff)  # Plus proche = plus similaire
                similarity_scores.append(similarity)
    
    # Similarité basée sur les exercices tentés
    attempts1 = StudentExerciseAttempt.objects.filter(student=student1).values_list('exercise', flat=True)
    attempts2 = StudentExerciseAttempt.objects.filter(student=student2).values_list('exercise', flat=True)
    
    common_exercises = set(attempts1) & set(attempts2)
    total_exercises = set(attempts1) | set(attempts2)
    
    exercise_similarity = 0
    if total_exercises:
        exercise_similarity = (len(common_exercises) / len(total_exercises)) * 100
    
    # Moyenne des similarités
    if similarity_scores:
        score_similarity = sum(similarity_scores) / len(similarity_scores)
    else:
        score_similarity = 0
    
    # Similarité globale (moyenne pondérée)
    overall_similarity = (score_similarity * 0.6) + (exercise_similarity * 0.4)
    
    return {
        'similarity': round(overall_similarity, 2),
        'common_subjects': len(common_subjects),
        'common_exercises': len(common_exercises)
    }


def knn_recommend_courses(student, k=5):
    """
    Recommandation de cours basée sur KNN (K-Nearest Neighbors)
    Trouve les K étudiants les plus similaires et recommande leurs cours
    """
    all_students = Student.objects.exclude(id=student.id)
    
    # Calculer la similarité avec tous les autres étudiants
    similarities = []
    for other_student in all_students:
        similarity_data = calculate_student_similarity(student, other_student)
        if similarity_data['similarity'] > 0:
            similarities.append({
                'student': other_student,
                'similarity': similarity_data['similarity']
            })
    
    # Trier par similarité et prendre les K plus proches
    similarities.sort(key=lambda x: x['similarity'], reverse=True)
    k_nearest = similarities[:k]
    
    # Recommander les cours que les K plus proches ont suivis
    recommended_courses = {}
    
    for neighbor in k_nearest:
        neighbor_scores = ExamScore.objects.filter(student=neighbor['student'])
        for score in neighbor_scores:
            # Trouver ou créer un cours basé sur le nom de l'examen
            course_name = score.exam_name
            if course_name not in recommended_courses:
                recommended_courses[course_name] = {
                    'score': 0,
                    'count': 0,
                    'neighbors': []
                }
            
            # Score de recommandation basé sur la similarité et le score de l'étudiant
            recommendation_score = neighbor['similarity'] * (score.final_score / 100)
            recommended_courses[course_name]['score'] += recommendation_score
            recommended_courses[course_name]['count'] += 1
            recommended_courses[course_name]['neighbors'].append(neighbor['student'].student_id)
    
    # Normaliser les scores
    recommendations = []
    for course_name, data in recommended_courses.items():
        if data['count'] > 0:
            avg_score = (data['score'] / data['count']) * 100
            recommendations.append({
                'course_name': course_name,
                'score': round(avg_score, 2),
                'reason': f"Recommandé par {data['count']} étudiant(s) similaire(s)",
                'algorithm': 'knn'
            })
    
    # Trier par score
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    return recommendations


def content_based_recommend_exercises(student, subject=None, limit=10):
    """
    Recommandation d'exercices basée sur le contenu (Content-Based)
    Recommande des exercices similaires à ceux que l'étudiant a déjà réussis
    """
    # Exercices que l'étudiant a réussis
    successful_attempts = StudentExerciseAttempt.objects.filter(
        student=student,
        is_correct=True
    ).select_related('exercise')
    
    if not successful_attempts.exists():
        # Si pas d'exercices réussis, recommander des exercices faciles
        exercises = Exercise.objects.filter(difficulty='easy')
        if subject:
            exercises = exercises.filter(subject=subject)
        exercises = exercises[:limit]
        
        recommendations = []
        for exercise in exercises:
            recommendations.append({
                'exercise': exercise,
                'score': 50,  # Score par défaut
                'reason': 'Exercice adapté pour débuter',
                'algorithm': 'content_based'
            })
        return recommendations
    
    # Analyser les exercices réussis
    successful_exercises = [attempt.exercise for attempt in successful_attempts]
    successful_subjects = set([ex.subject for ex in successful_exercises])
    successful_difficulties = [ex.difficulty for ex in successful_exercises]
    avg_difficulty = sum([1 if d == 'easy' else 2 if d == 'medium' else 3 for d in successful_difficulties]) / len(successful_difficulties) if successful_difficulties else 2
    
    # Recommander des exercices similaires
    recommendations = []
    
    # Chercher dans les mêmes matières
    for subject_obj in successful_subjects:
        exercises = Exercise.objects.filter(subject=subject_obj).exclude(
            id__in=[ex.id for ex in successful_exercises]
        )
        
        # Filtrer par difficulté similaire
        if avg_difficulty < 1.5:
            exercises = exercises.filter(difficulty='easy')
        elif avg_difficulty < 2.5:
            exercises = exercises.filter(difficulty__in=['easy', 'medium'])
        
        for exercise in exercises[:limit]:
            # Score basé sur la similarité de difficulté et de matière
            score = 70  # Score de base
            if exercise.difficulty in successful_difficulties:
                score += 20
            if exercise.subject in successful_subjects:
                score += 10
            
            recommendations.append({
                'exercise': exercise,
                'score': min(100, score),
                'reason': f'Similaire aux exercices que vous avez réussis en {subject_obj.name}',
                'algorithm': 'content_based'
            })
    
    # Trier et limiter
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    return recommendations[:limit]


def hybrid_recommend(student, limit=10):
    """
    Recommandation hybride combinant KNN et Content-Based
    """
    # Recommandations KNN
    knn_recs = knn_recommend_courses(student, k=5)
    
    # Recommandations Content-Based
    content_recs = content_based_recommend_exercises(student, limit=limit)
    
    # Combiner et pondérer
    recommendations = []
    
    # Ajouter les recommandations d'exercices (Content-Based)
    for rec in content_recs:
        recommendations.append({
            'type': 'exercise',
            'item': rec['exercise'],
            'score': rec['score'] * 0.6,  # Poids pour Content-Based
            'reason': rec['reason'],
            'algorithm': 'hybrid'
        })
    
    # Ajouter les recommandations de cours (KNN)
    for rec in knn_recs[:5]:  # Top 5 cours
        recommendations.append({
            'type': 'course',
            'item': rec['course_name'],
            'score': rec['score'] * 0.4,  # Poids pour KNN
            'reason': rec['reason'],
            'algorithm': 'hybrid'
        })
    
    # Trier par score combiné
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    return recommendations[:limit]


def generate_quiz_questions(subject, difficulty='medium', num_questions=10, chapters=None):
    """
    Génère automatiquement des questions de quiz
    Version simple - peut être améliorée avec GPT/transformers
    """
    questions = []
    
    # Récupérer les exercices existants comme base
    exercises = Exercise.objects.filter(subject=subject, difficulty=difficulty)
    if chapters:
        # Filtrer par chapitres si spécifié
        exercises = exercises.filter(tags__overlap=chapters)
    
    # Si pas assez d'exercices, créer des questions génériques
    if exercises.count() < num_questions:
        # Générer des questions basiques
        for i in range(num_questions - exercises.count()):
            question_num = i + 1
            questions.append({
                'question': f"Question {question_num}: Expliquez le concept principal de {subject.name}.",
                'type': 'short_answer',
                'options': [],
                'correct_answer': f"Réponse attendue pour la question {question_num}",
                'points': 10,
                'difficulty': difficulty
            })
    
    # Ajouter des questions basées sur les exercices existants
    for exercise in exercises[:num_questions]:
        if exercise.exercise_type == 'multiple_choice':
            # Pour QCM, extraire les options si disponibles
            questions.append({
                'question': exercise.question,
                'type': 'multiple_choice',
               # 'options': exercise.tags[:4] if exercise.tags else ['Option A', 'Option B', 'Option C', 'Option D'],
               'options': [str(tag) for tag in exercise.tags[:4]] if exercise.tags else ['Option A', 'Option B', 'Option C', 'Option D'],

                'correct_answer': exercise.solution,
                'points': 10,
                'difficulty': exercise.difficulty
            })
        else:
            questions.append({
                'question': exercise.question,
                'type': exercise.exercise_type,
                'options': [],
                'correct_answer': exercise.solution,
                'points': 10,
                'difficulty': exercise.difficulty
            })
    
    return questions[:num_questions]


def simulate_academic_change(student, change_type, parameters):
    """
    Simule l'impact d'un changement académique
    """
    # Récupérer les données actuelles
    exam_scores = ExamScore.objects.filter(student=student)
    current_avg = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    attendances = Attendance.objects.filter(student=student)
    attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100) if attendances.exists() else 0
    
    study_hours = StudentExerciseAttempt.objects.filter(student=student).count()
    
    predicted_impact = {
        'current_score': round(current_avg, 2),
        'predicted_score': round(current_avg, 2),
        'score_change': 0,
        'current_attendance': round(attendance_rate, 2),
        'predicted_attendance': round(attendance_rate, 2),
        'attendance_change': 0
    }
    
    if change_type == 'schedule_change':
        # Changement d'horaires - impact sur la présence
        predicted_impact['predicted_attendance'] = min(100, attendance_rate + 5)
        predicted_impact['attendance_change'] = 5
        predicted_impact['predicted_score'] = min(100, current_avg + 2)
        predicted_impact['score_change'] = 2
        
    elif change_type == 'study_hours_increase':
        # Augmentation des heures d'étude
        hours_increase = parameters.get('hours', 5)
        score_improvement = min(10, hours_increase * 0.5)
        predicted_impact['predicted_score'] = min(100, current_avg + score_improvement)
        predicted_impact['score_change'] = round(score_improvement, 2)
        
    elif change_type == 'course_addition':
        # Ajout d'un cours supplémentaire
        predicted_impact['predicted_score'] = min(100, current_avg + 3)
        predicted_impact['score_change'] = 3
        
    elif change_type == 'intervention':
        # Intervention (soutien, etc.)
        intervention_type = parameters.get('type', 'support')
        if intervention_type == 'support':
            predicted_impact['predicted_score'] = min(100, current_avg + 5)
            predicted_impact['score_change'] = 5
        elif intervention_type == 'motivation':
            predicted_impact['predicted_attendance'] = min(100, attendance_rate + 10)
            predicted_impact['attendance_change'] = 10
            predicted_impact['predicted_score'] = min(100, current_avg + 3)
            predicted_impact['score_change'] = 3
    
    # Calculer la confiance basée sur les données disponibles
    confidence = min(95, 50 + (exam_scores.count() * 3) + (attendances.count() * 0.5))
    predicted_impact['confidence'] = round(confidence, 1)
    
    return predicted_impact




