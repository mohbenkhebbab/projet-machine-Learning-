from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
from .models import (
    Student, ExamScore, Attendance, Schedule, StudyHours, StudyGoal, PomodoroSession,
    Badge, StudentBadge, Note, PerformancePrediction, EmotionalAnalysis, StudentClassification,
    AbsenteeismPrediction, InterventionSuggestion, AIAlert, ChatMessage, AdvancedPerformancePrediction,
    Subject, Course, Exercise, CourseRecommendation, ExerciseRecommendation,
    AcademicSimulation, GeneratedQuiz, StudentExerciseAttempt
)
from .ai_utils import (
    analyze_emotion_from_text, generate_ai_coach_response, generate_action_plan,
    classify_student, predict_absenteeism, generate_intervention_suggestions,
    generate_ai_alerts, advanced_performance_prediction, chatbot_response
)
from .recommendation_utils import (
    knn_recommend_courses, content_based_recommend_exercises, hybrid_recommend,
    generate_quiz_questions, simulate_academic_change
)
from .ml_pipeline import (
    OUTPUT_ROOT,
    available_classifiers,
    available_regressors,
    load_results_snapshot,
    run_full_analysis,
)
from .forms import StudentRegistrationForm, ExamScoreForm, ScheduleForm, AttendanceForm
import pandas as pd
import numpy as np
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent


def is_admin(user):
    return user.is_staff or user.is_superuser


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard:home')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    return render(request, 'dashboard/login.html')


@login_required
def home(request):
    """Page d'accueil selon le type d'utilisateur"""
    if is_admin(request.user):
        return redirect('dashboard:admin_dashboard')
    else:
        try:
            # Vérifier si l'utilisateur a un profil étudiant
            request.user.student_profile
            return redirect('dashboard:student_dashboard')
        except:
            # Si pas de profil étudiant, rediriger vers login avec message
            messages.warning(request, 'Vous n\'avez pas de profil étudiant. Contactez l\'administrateur.')
            return redirect('dashboard:login')


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Dashboard administrateur"""
    # Statistiques générales
    total_students = Student.objects.count()
    total_exams = ExamScore.objects.count()
    avg_final_score = ExamScore.objects.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # Données pour graphiques
    students = Student.objects.all()
    exam_scores = ExamScore.objects.all()
    
    # Distribution des scores
    score_ranges = {
        'range_0_50': exam_scores.filter(final_score__lt=50).count(),
        'range_50_60': exam_scores.filter(final_score__gte=50, final_score__lt=60).count(),
        'range_60_70': exam_scores.filter(final_score__gte=60, final_score__lt=70).count(),
        'range_70_80': exam_scores.filter(final_score__gte=70, final_score__lt=80).count(),
        'range_80_90': exam_scores.filter(final_score__gte=80, final_score__lt=90).count(),
        'range_90_100': exam_scores.filter(final_score__gte=90).count(),
    }
    
    # Top étudiants
    top_students = exam_scores.values('student__student_id', 'student__user__first_name', 
                                      'student__user__last_name').annotate(
        avg_score=Avg('final_score')
    ).order_by('-avg_score')[:10]
    
    # Présence moyenne
    attendance_stats = Attendance.objects.values('student').annotate(
        total=Count('id'),
        present=Count('id', filter=Q(present=True))
    )
    
    context = {
        'total_students': total_students,
        'total_exams': total_exams,
        'avg_final_score': round(avg_final_score, 2),
        'score_ranges': score_ranges,
        'top_students': top_students,
        'attendance_stats': attendance_stats,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def algorithm_visualization(request):
    """Visualisation et pilotage des algorithmes ML"""

    def _parse_ratio(raw_value, default_value):
        """
        Accepte aussi bien '0.8' que '0,8' et retombe sur une valeur sûre en cas d'erreur.
        """
        if raw_value in (None, ""):
            return float(default_value)
        try:
            return float(str(raw_value).replace(",", "."))
        except (TypeError, ValueError):
            return float(default_value)

    snapshot = load_results_snapshot()
    regression_results = snapshot.get('regression', {})
    classification_results = snapshot.get('classification', {})
    best_models = snapshot.get('best_models', {})
    dataset_meta = snapshot.get('dataset', {})
    artifacts = snapshot.get('artifacts', {})
    
    train_ratio_default = float(dataset_meta.get('train_ratio', 0.8) or 0.8)
    selected_regressor = request.GET.get('regressor') or best_models.get('regression')
    selected_classifier = request.GET.get('classifier') or best_models.get('classification')
    current_train_ratio = _parse_ratio(request.GET.get('train_ratio'), train_ratio_default)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'retrain':
            requested_ratio = _parse_ratio(
                request.POST.get('train_ratio'), current_train_ratio
            )
            regressors_to_run = request.POST.getlist('regressors') or available_regressors()
            classifiers_to_run = request.POST.getlist('classifiers') or available_classifiers()
            run_full_analysis(
                train_ratio=requested_ratio,
                selected_regressors=regressors_to_run,
                selected_classifiers=classifiers_to_run,
            )
            messages.success(request, "Modèles recalculés avec succès 🎯")
            return redirect(
                f"{request.path}?train_ratio={requested_ratio}"
                f"&regressor={selected_regressor or ''}&classifier={selected_classifier or ''}"
            )
        elif action == 'set-preferred':
            pref_reg = request.POST.get('preferred_regressor') or selected_regressor
            pref_clf = request.POST.get('preferred_classifier') or selected_classifier
            request.session['preferred_regressor'] = pref_reg
            request.session['preferred_classifier'] = pref_clf
            messages.success(request, "Préférences sauvegardées.")
            return redirect(
                f"{request.path}?train_ratio={current_train_ratio}"
                f"&regressor={pref_reg or ''}&classifier={pref_clf or ''}"
            )
    
    preferred_regressor = request.session.get('preferred_regressor') or selected_regressor
    preferred_classifier = request.session.get('preferred_classifier') or selected_classifier
    
    models_path = OUTPUT_ROOT / 'models'
    available_models = {
        name: name in regression_results or name in classification_results
        for name in (available_regressors() + available_classifiers())
    }
    
    plots_info = {
        'regression': (OUTPUT_ROOT / 'plots' / 'regression_rmse.png').exists(),
        'classification': (OUTPUT_ROOT / 'plots' / 'classification_accuracy.png').exists(),
    }
    
    context = {
        'results': {
            'regression': regression_results,
            'classification': classification_results,
        },
        'best_models': best_models,
        'dataset_meta': dataset_meta,
        'current_train_ratio': current_train_ratio,
        'regression_choices': available_regressors(),
        'classification_choices': available_classifiers(),
        'selected_regressor': selected_regressor,
        'selected_classifier': selected_classifier,
        'preferred_regressor': preferred_regressor,
        'preferred_classifier': preferred_classifier,
        'selected_reg_metrics': regression_results.get(selected_regressor),
        'selected_clf_metrics': classification_results.get(selected_classifier),
        'available_models': available_models,
        'plots_info': plots_info,
        'artifacts_dir': OUTPUT_ROOT,
        'artifacts': artifacts,
        'models_path_exists': models_path.exists(),
    }
    return render(request, 'dashboard/algorithm_visualization.html', context)


@login_required
@user_passes_test(is_admin)
def manage_schedules(request):
    """Gestion des créneaux par l'admin"""
    if request.method == 'POST':
        form = ScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.created_by = request.user
            schedule.save()
            messages.success(request, 'Créneau créé avec succès!')
            return redirect('dashboard:manage_schedules')
    else:
        form = ScheduleForm()
    
    schedules = Schedule.objects.all().order_by('-start_time')
    students = Student.objects.all()
    
    context = {
        'form': form,
        'schedules': schedules,
        'students': students,
    }
    return render(request, 'dashboard/manage_schedules.html', context)


@login_required
@user_passes_test(is_admin)
def student_management(request):
    """Gestion des étudiants"""
    students = Student.objects.all()
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student = Student.objects.create(
                user=user,
                student_id=form.cleaned_data['student_id'],
                age=form.cleaned_data['age'],
                gender=form.cleaned_data['gender'],
                previous_gpa=form.cleaned_data.get('previous_gpa', 0.0),
            )
            messages.success(request, f'Étudiant {student.student_id} créé avec succès!')
            return redirect('dashboard:student_management')
    else:
        form = StudentRegistrationForm()
    
    context = {
        'students': students,
        'form': form,
    }
    return render(request, 'dashboard/student_management.html', context)


@login_required
def student_dashboard(request):
    """Dashboard étudiant"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Scores d'examens
    exam_scores = ExamScore.objects.filter(student=student).order_by('-date_created')
    avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # Présence
    attendances_all = Attendance.objects.filter(student=student).order_by('-date')
    attendances = attendances_all[:30]  # Pour l'affichage
    total_attendance = attendances_all.count()
    present_count = attendances_all.filter(present=True).count()
    attendance_rate = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    # Créneaux
    schedules = Schedule.objects.filter(student=student).order_by('start_time')
    
    # Heures d'étude
    study_hours = StudyHours.objects.filter(student=student).order_by('-date')[:30]
    total_study_hours = sum([s.hours for s in study_hours]) if study_hours else 0
    
    context = {
        'student': student,
        'exam_scores': exam_scores,
        'avg_score': round(avg_score, 2),
        'attendances': attendances,
        'attendance_rate': round(attendance_rate, 2),
        'schedules': schedules,
        'study_hours': study_hours,
        'total_study_hours': round(total_study_hours, 2),
    }
    return render(request, 'dashboard/student_dashboard.html', context)


@login_required
def student_scores(request):
    """Vue détaillée des scores"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    exam_scores = ExamScore.objects.filter(student=student).order_by('-date_created')
    
    context = {
        'student': student,
        'exam_scores': exam_scores,
    }
    return render(request, 'dashboard/student_scores.html', context)


@login_required
def student_schedules(request):
    """Vue des créneaux de l'étudiant"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    schedules = Schedule.objects.filter(student=student).order_by('start_time')
    
    context = {
        'student': student,
        'schedules': schedules,
    }
    return render(request, 'dashboard/student_schedules.html', context)


@login_required
def student_attendance(request):
    """Vue de la présence de l'étudiant"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    attendances = Attendance.objects.filter(student=student).order_by('-date')
    
    # Statistiques
    total = attendances.count()
    present = attendances.filter(present=True).count()
    absent = total - present
    rate = (present / total * 100) if total > 0 else 0
    
    context = {
        'student': student,
        'attendances': attendances,
        'total': total,
        'present': present,
        'absent': absent,
        'rate': round(rate, 2),
    }
    return render(request, 'dashboard/student_attendance.html', context)


@login_required
def pomodoro_timer(request):
    """Timer Pomodoro pour les étudiants"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Récupérer les sessions récentes
    recent_sessions = PomodoroSession.objects.filter(student=student).order_by('-start_time')[:10]
    total_sessions = PomodoroSession.objects.filter(student=student, completed=True).count()
    total_minutes = sum([s.duration for s in PomodoroSession.objects.filter(student=student, completed=True)])
    
    context = {
        'student': student,
        'recent_sessions': recent_sessions,
        'total_sessions': total_sessions,
        'total_minutes': total_minutes,
        'total_hours': round(total_minutes / 60, 2),
    }
    return render(request, 'dashboard/pomodoro_timer.html', context)


@login_required
@require_http_methods(["POST"])
def save_pomodoro_session(request):
    """Sauvegarder une session Pomodoro"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Profil étudiant non trouvé'}, status=400)
    
    duration = int(request.POST.get('duration', 25))
    subject = request.POST.get('subject', '')
    notes = request.POST.get('notes', '')
    completed = request.POST.get('completed', 'false') == 'true'
    
    session = PomodoroSession.objects.create(
        student=student,
        duration=duration,
        subject=subject,
        notes=notes,
        completed=completed
    )
    
    return JsonResponse({
        'success': True,
        'session_id': session.id,
        'message': 'Session Pomodoro sauvegardée avec succès!'
    })


@login_required
def study_goals(request):
    """Gestion des objectifs d'étude"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    goals = StudyGoal.objects.filter(student=student).order_by('-created_at')
    
    context = {
        'student': student,
        'goals': goals,
    }
    return render(request, 'dashboard/study_goals.html', context)


@login_required
def create_study_goal(request):
    """Créer un objectif d'étude"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        target_hours = float(request.POST.get('target_hours', 0))
        deadline = request.POST.get('deadline') or None
        
        goal = StudyGoal.objects.create(
            student=student,
            title=title,
            description=description,
            target_hours=target_hours,
            deadline=deadline
        )
        messages.success(request, f'Objectif "{title}" créé avec succès!')
        return redirect('dashboard:study_goals')
    
    return redirect('dashboard:study_goals')


@login_required
def update_study_goal(request, goal_id):
    """Mettre à jour un objectif d'étude"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    goal = get_object_or_404(StudyGoal, id=goal_id, student=student)
    
    if request.method == 'POST':
        current_hours = float(request.POST.get('current_hours', 0))
        goal.current_hours = current_hours
        if current_hours >= goal.target_hours:
            goal.completed = True
        goal.save()
        messages.success(request, 'Objectif mis à jour avec succès!')
    
    return redirect('dashboard:study_goals')


@login_required
def badges_and_achievements(request):
    """Vue des badges et réalisations"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Badges obtenus
    earned_badges = StudentBadge.objects.filter(student=student)
    earned_badge_ids = [b.badge.id for b in earned_badges]
    
    # Tous les badges disponibles
    all_badges = Badge.objects.all()
    
    # Calculer les statistiques
    total_badges = Badge.objects.count()
    earned_count = earned_badges.count()
    completion_rate = (earned_count / total_badges * 100) if total_badges > 0 else 0
    
    # Vérifier et attribuer automatiquement des badges
    check_and_award_badges(student)
    
    context = {
        'student': student,
        'earned_badges': earned_badges,
        'all_badges': all_badges,
        'earned_badge_ids': earned_badge_ids,
        'total_badges': total_badges,
        'earned_count': earned_count,
        'completion_rate': round(completion_rate, 1),
    }
    return render(request, 'dashboard/badges.html', context)


def check_and_award_badges(student):
    """Vérifier et attribuer automatiquement des badges"""
    
    # Badge: Premier Score
    if ExamScore.objects.filter(student=student).exists():
        badge, _ = Badge.objects.get_or_create(
            name='Premier Pas',
            defaults={
                'description': 'Vous avez obtenu votre premier score!',
                'icon': 'bi-star-fill',
                'color': 'success',
                'criteria': 'Obtenir au moins un score d\'examen'
            }
        )
        StudentBadge.objects.get_or_create(student=student, badge=badge)
    
    # Badge: Excellent Étudiant
    avg_score = ExamScore.objects.filter(student=student).aggregate(avg=Avg('final_score'))['avg'] or 0
    if avg_score >= 90:
        badge, _ = Badge.objects.get_or_create(
            name='Excellent Étudiant',
            defaults={
                'description': 'Moyenne supérieure à 90%!',
                'icon': 'bi-trophy-fill',
                'color': 'warning',
                'criteria': 'Avoir une moyenne supérieure à 90%'
            }
        )
        StudentBadge.objects.get_or_create(student=student, badge=badge)
    
    # Badge: Présence Parfaite
    recent_attendance = Attendance.objects.filter(
        student=student,
        date__gte=timezone.now().date() - timedelta(days=30)
    )
    if recent_attendance.exists() and recent_attendance.filter(present=False).count() == 0:
        badge, _ = Badge.objects.get_or_create(
            name='Présence Parfaite',
            defaults={
                'description': '100% de présence sur les 30 derniers jours!',
                'icon': 'bi-check-circle-fill',
                'color': 'success',
                'criteria': '100% de présence sur 30 jours'
            }
        )
        StudentBadge.objects.get_or_create(student=student, badge=badge)
    
    # Badge: Marathon Pomodoro
    pomodoro_count = PomodoroSession.objects.filter(student=student, completed=True).count()
    if pomodoro_count >= 50:
        badge, _ = Badge.objects.get_or_create(
            name='Marathon Pomodoro',
            defaults={
                'description': '50 sessions Pomodoro complétées!',
                'icon': 'bi-hourglass-split',
                'color': 'info',
                'criteria': 'Compléter 50 sessions Pomodoro'
            }
        )
        StudentBadge.objects.get_or_create(student=student, badge=badge)
    
    # Badge: Objectif Atteint
    completed_goals = StudyGoal.objects.filter(student=student, completed=True).count()
    if completed_goals >= 5:
        badge, _ = Badge.objects.get_or_create(
            name='Maître des Objectifs',
            defaults={
                'description': '5 objectifs d\'étude complétés!',
                'icon': 'bi-flag-fill',
                'color': 'primary',
                'criteria': 'Compléter 5 objectifs d\'étude'
            }
        )
        StudentBadge.objects.get_or_create(student=student, badge=badge)


@login_required
def notes_and_reminders(request):
    """Gestion des notes et rappels"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    notes = Note.objects.filter(student=student).order_by('-created_at')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        reminder_date = request.POST.get('reminder_date') or None
        priority = request.POST.get('priority', 'medium')
        
        if title:
            Note.objects.create(
                student=student,
                title=title,
                content=content,
                reminder_date=reminder_date,
                priority=priority
            )
            messages.success(request, 'Note créée avec succès!')
            return redirect('dashboard:notes')
    
    context = {
        'student': student,
        'notes': notes,
    }
    return render(request, 'dashboard/notes.html', context)


@login_required
def update_note(request, note_id):
    """Mettre à jour une note"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    note = get_object_or_404(Note, id=note_id, student=student)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'toggle_complete':
            note.is_completed = not note.is_completed
            note.save()
            messages.success(request, 'Note mise à jour!')
        elif action == 'delete':
            note.delete()
            messages.success(request, 'Note supprimée!')
        else:
            note.title = request.POST.get('title', note.title)
            note.content = request.POST.get('content', note.content)
            note.priority = request.POST.get('priority', note.priority)
            note.reminder_date = request.POST.get('reminder_date') or None
            note.save()
            messages.success(request, 'Note mise à jour!')
    
    return redirect('dashboard:notes')


@login_required
def performance_predictions(request):
    """Prédictions de performance avec ML"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Calculer une prédiction basée sur les données historiques
    exam_scores = ExamScore.objects.filter(student=student)
    attendances = Attendance.objects.filter(student=student)
    study_hours = StudyHours.objects.filter(student=student)
    
    # Prédiction simple basée sur la moyenne et les tendances
    if exam_scores.exists():
        avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
        recent_scores = exam_scores[:5]
        recent_avg = sum([s.final_score for s in recent_scores]) / len(recent_scores) if recent_scores else avg_score
        
        # Facteurs
        attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100) if attendances.exists() else 0
        total_study_hours = sum([s.hours for s in study_hours]) if study_hours.exists() else 0
        
        # Prédiction basée sur la tendance
        trend = recent_avg - avg_score
        predicted_score = recent_avg + (trend * 0.3)  # Ajustement basé sur la tendance
        
        # Limiter entre 0 et 100
        predicted_score = max(0, min(100, predicted_score))
        
        # Calculer la confiance
        confidence = min(95, 60 + (len(exam_scores) * 2) + (attendance_rate * 0.2))
        
        factors = {
            'moyenne_actuelle': round(avg_score, 2),
            'tendance': 'positive' if trend > 0 else 'négative' if trend < 0 else 'stable',
            'taux_presence': round(attendance_rate, 1),
            'heures_etude': round(total_study_hours, 1),
            'nombre_examens': exam_scores.count()
        }
        
        # Sauvegarder la prédiction
        prediction = PerformancePrediction.objects.create(
            student=student,
            predicted_score=round(predicted_score, 2),
            confidence=round(confidence, 1),
            factors=factors
        )
    else:
        prediction = None
        predicted_score = None
        confidence = None
        factors = {}
    
    # Récupérer les prédictions précédentes
    previous_predictions = PerformancePrediction.objects.filter(student=student).order_by('-created_at')[:10]
    
    context = {
        'student': student,
        'prediction': prediction,
        'predicted_score': predicted_score,
        'confidence': confidence,
        'factors': factors,
        'previous_predictions': previous_predictions,
    }
    return render(request, 'dashboard/predictions.html', context)


@login_required
def personalized_recommendations(request):
    """Recommandations personnalisées"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    recommendations = []
    
    # Analyser les données de l'étudiant
    exam_scores = ExamScore.objects.filter(student=student)
    attendances = Attendance.objects.filter(student=student)
    study_hours = StudyHours.objects.filter(student=student)
    goals = StudyGoal.objects.filter(student=student, completed=False)
    
    # Recommandation 1: Améliorer les scores faibles
    if exam_scores.exists():
        avg_score = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
        if avg_score < 70:
            recommendations.append({
                'type': 'warning',
                'icon': 'bi-exclamation-triangle',
                'title': 'Améliorer vos scores',
                'message': f'Votre moyenne actuelle est de {avg_score:.1f}%. Concentrez-vous sur les matières où vous avez les scores les plus bas.',
                'action': 'Voir mes scores',
                'action_url': 'dashboard:student_scores'
            })
    
    # Recommandation 2: Présence
    if attendances.exists():
        attendance_rate = (attendances.filter(present=True).count() / attendances.count() * 100)
        if attendance_rate < 80:
            recommendations.append({
                'type': 'danger',
                'icon': 'bi-calendar-x',
                'title': 'Améliorer votre présence',
                'message': f'Votre taux de présence est de {attendance_rate:.1f}%. Une meilleure assiduité peut améliorer vos résultats.',
                'action': 'Voir ma présence',
                'action_url': 'dashboard:student_attendance'
            })
    
    # Recommandation 3: Heures d'étude
    recent_study_hours = study_hours.filter(date__gte=timezone.now().date() - timedelta(days=7))
    weekly_hours = sum([s.hours for s in recent_study_hours])
    if weekly_hours < 10:
        recommendations.append({
            'type': 'info',
            'icon': 'bi-clock',
            'title': 'Augmenter le temps d\'étude',
            'message': f'Vous avez étudié {weekly_hours:.1f}h cette semaine. Essayez d\'atteindre au moins 10h par semaine.',
            'action': 'Utiliser Pomodoro',
            'action_url': 'dashboard:pomodoro_timer'
        })
    
    # Recommandation 4: Objectifs
    if goals.exists():
        upcoming_deadlines = [g for g in goals if g.deadline and g.deadline <= timezone.now().date() + timedelta(days=7)]
        if upcoming_deadlines:
            recommendations.append({
                'type': 'primary',
                'icon': 'bi-flag',
                'title': 'Objectifs à échéance proche',
                'message': f'Vous avez {len(upcoming_deadlines)} objectif(s) avec une échéance dans les 7 prochains jours.',
                'action': 'Voir mes objectifs',
                'action_url': 'dashboard:study_goals'
            })
    
    # Recommandation 5: Pas de données
    if not exam_scores.exists() and not attendances.exists():
        recommendations.append({
            'type': 'secondary',
            'icon': 'bi-info-circle',
            'title': 'Commencer votre parcours',
            'message': 'Ajoutez vos premières données pour recevoir des recommandations personnalisées.',
            'action': None,
            'action_url': None
        })
    
    context = {
        'student': student,
        'recommendations': recommendations,
    }
    return render(request, 'dashboard/recommendations.html', context)


@login_required
def peer_comparison(request):
    """Comparaison anonymisée avec les pairs"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Statistiques de l'étudiant
    student_scores = ExamScore.objects.filter(student=student)
    student_avg = student_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    student_attendance = Attendance.objects.filter(student=student)
    student_attendance_rate = (student_attendance.filter(present=True).count() / student_attendance.count() * 100) if student_attendance.exists() else 0
    
    # Statistiques globales (anonymisées)
    all_scores = ExamScore.objects.all()
    all_avg = all_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    all_attendance = Attendance.objects.all()
    all_attendance_rate = (all_attendance.filter(present=True).count() / all_attendance.count() * 100) if all_attendance.exists() else 0
    
    # Percentile
    better_students = ExamScore.objects.values('student').annotate(
        avg=Avg('final_score')
    ).filter(avg__gt=student_avg).count()
    total_students_with_scores = ExamScore.objects.values('student').distinct().count()
    percentile = ((total_students_with_scores - better_students) / total_students_with_scores * 100) if total_students_with_scores > 0 else 50
    
    # Distribution des scores
    score_distribution = {
        'excellent': all_scores.filter(final_score__gte=90).count(),
        'good': all_scores.filter(final_score__gte=80, final_score__lt=90).count(),
        'average': all_scores.filter(final_score__gte=70, final_score__lt=80).count(),
        'below_average': all_scores.filter(final_score__lt=70).count(),
    }
    
    context = {
        'student': student,
        'student_avg': round(student_avg, 2),
        'student_attendance_rate': round(student_attendance_rate, 1),
        'all_avg': round(all_avg, 2),
        'all_attendance_rate': round(all_attendance_rate, 1),
        'percentile': round(percentile, 1),
        'score_distribution': score_distribution,
        'total_students': total_students_with_scores,
    }
    return render(request, 'dashboard/peer_comparison.html', context)


@login_required
def trends_analysis(request):
    """Analyse de tendances et insights"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    import json
    
    # Scores sur les 6 derniers mois
    six_months_ago = timezone.now() - timedelta(days=180)
    recent_scores = ExamScore.objects.filter(
        student=student,
        date_created__gte=six_months_ago
    ).order_by('date_created')
    
    # Données pour graphique
    score_data = {
        'dates': [s.date_created.strftime('%Y-%m-%d') for s in recent_scores],
        'scores': [float(s.final_score) for s in recent_scores],
    }
    
    # Tendance
    if len(recent_scores) >= 2:
        first_half = recent_scores[:len(recent_scores)//2]
        second_half = recent_scores[len(recent_scores)//2:]
        first_avg = sum([s.final_score for s in first_half]) / len(first_half)
        second_avg = sum([s.final_score for s in second_half]) / len(second_half)
        trend_direction = 'positive' if second_avg > first_avg else 'negative' if second_avg < first_avg else 'stable'
        trend_value = abs(second_avg - first_avg)
    else:
        trend_direction = 'stable'
        trend_value = 0
    
    # Insights
    insights = []
    
    if recent_scores.exists():
        best_score = max(recent_scores, key=lambda x: x.final_score)
        worst_score = min(recent_scores, key=lambda x: x.final_score)
        
        insights.append({
            'type': 'success',
            'icon': 'bi-trophy',
            'title': 'Meilleur Score',
            'message': f'Votre meilleur score est {best_score.final_score:.1f}% dans {best_score.exam_name}',
        })
        
        if worst_score.final_score < 70:
            insights.append({
                'type': 'warning',
                'icon': 'bi-exclamation-triangle',
                'title': 'Attention',
                'message': f'Votre score le plus bas est {worst_score.final_score:.1f}% dans {worst_score.exam_name}. Concentrez-vous sur cette matière.',
            })
    
    # Présence mensuelle
    monthly_attendance = {}
    for i in range(6):
        month_start = timezone.now().date() - timedelta(days=30*(i+1))
        month_end = timezone.now().date() - timedelta(days=30*i)
        month_attendance = Attendance.objects.filter(
            student=student,
            date__gte=month_start,
            date__lt=month_end
        )
        if month_attendance.exists():
            rate = (month_attendance.filter(present=True).count() / month_attendance.count() * 100)
            monthly_attendance[month_start.strftime('%Y-%m')] = round(rate, 1)
    
    context = {
        'student': student,
        'score_data': json.dumps(score_data),
        'trend_direction': trend_direction,
        'trend_value': round(trend_value, 2),
        'insights': insights,
        'monthly_attendance': json.dumps(monthly_attendance),
    }
    return render(request, 'dashboard/trends.html', context)


# ========== NOUVELLES FONCTIONNALITÉS IA ==========

@login_required
@require_http_methods(["POST"])
def analyze_emotion(request):
    """Analyse émotionnelle en temps réel"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Profil étudiant non trouvé'}, status=400)
    
    message = request.POST.get('message', '')
    if not message:
        return JsonResponse({'error': 'Message requis'}, status=400)
    
    # Analyse émotionnelle
    analysis = analyze_emotion_from_text(message)
    
    # Génération de la réponse du coach
    ai_response = generate_ai_coach_response(analysis, student)
    action_plan = generate_action_plan(analysis, student)
    
    # Sauvegarde
    emotional_analysis = EmotionalAnalysis.objects.create(
        student=student,
        message=message,
        emotions=analysis['emotions'],
        sentiment_score=analysis['sentiment_score'],
        detected_issues=analysis['issues'],
        ai_response=ai_response,
        action_plan=action_plan
    )
    
    return JsonResponse({
        'success': True,
        'emotions': analysis['emotions'],
        'sentiment_score': analysis['sentiment_score'],
        'issues': analysis['issues'],
        'ai_response': ai_response,
        'action_plan': action_plan,
        'analysis_id': emotional_analysis.id
    })


@login_required
def emotional_coach(request):
    """Interface du coach émotionnel"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Historique des analyses
    analyses = EmotionalAnalysis.objects.filter(student=student).order_by('-created_at')[:10]
    
    context = {
        'student': student,
        'analyses': analyses,
    }
    return render(request, 'dashboard/emotional_coach.html', context)


@login_required
def advanced_predictions(request):
    """Prédictions avancées avec risques"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Génération de la prédiction
    prediction_data = advanced_performance_prediction(student)
    
    # Sauvegarde
    prediction = AdvancedPerformancePrediction.objects.create(
        student=student,
        predicted_exam_score=prediction_data['predicted_exam_score'],
        dropout_risk=prediction_data['dropout_risk'],
        failure_risk_subjects=prediction_data['failure_risk_subjects'],
        confidence=prediction_data['confidence'],
        recommendations=prediction_data['recommendations']
    )
    
    # Prédictions précédentes
    previous_predictions = AdvancedPerformancePrediction.objects.filter(
        student=student
    ).order_by('-created_at')[:5]
    
    context = {
        'student': student,
        'prediction': prediction,
        'prediction_data': prediction_data,
        'previous_predictions': previous_predictions,
    }
    return render(request, 'dashboard/advanced_predictions.html', context)


@login_required
def educational_chatbot(request):
    """Chatbot éducatif"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Historique des conversations
    chat_history = ChatMessage.objects.filter(student=student).order_by('-created_at')[:20]
    
    context = {
        'student': student,
        'chat_history': reversed(chat_history),
    }
    return render(request, 'dashboard/chatbot.html', context)


@login_required
@require_http_methods(["POST"])
def chatbot_send_message(request):
    """Envoyer un message au chatbot"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Profil étudiant non trouvé'}, status=400)
    
    user_message = request.POST.get('message', '')
    subject = request.POST.get('subject', '')
    
    if not user_message:
        return JsonResponse({'error': 'Message requis'}, status=400)
    
    # Génération de la réponse
    response_data = chatbot_response(user_message, student, subject)
    
    # Sauvegarde
    chat_message = ChatMessage.objects.create(
        student=student,
        user_message=user_message,
        ai_response=response_data['response'],
        subject=subject,
        message_type=response_data['type']
    )
    
    return JsonResponse({
        'success': True,
        'response': response_data['response'],
        'message_type': response_data['type'],
        'message_id': chat_message.id
    })


@login_required
def intelligent_benchmarking(request):
    """Comparaison intelligente avancée"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Statistiques de l'étudiant
    exam_scores = ExamScore.objects.filter(student=student)
    student_avg = exam_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # Comparaison avec la moyenne de classe
    all_scores = ExamScore.objects.all()
    class_avg = all_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # Top 10%
    top_10_percent = all_scores.values('student').annotate(
        avg=Avg('final_score')
    ).order_by('-avg')[:max(1, Student.objects.count() // 10)]
    top_10_avg = sum([s['avg'] for s in top_10_percent]) / len(top_10_percent) if top_10_percent else 0
    
    # Historique personnel
    student_history = exam_scores.values('date_created__year', 'date_created__month').annotate(
        avg=Avg('final_score')
    ).order_by('date_created__year', 'date_created__month')
    
    # Jumeau statistique (profil similaire)
    similar_students = Student.objects.filter(
        age__range=(student.age - 2, student.age + 2),
        gender=student.gender,
        socioeconomic_status=student.socioeconomic_status
    ).exclude(id=student.id)
    
    similar_avg = 0
    if similar_students.exists():
        similar_scores = ExamScore.objects.filter(student__in=similar_students)
        if similar_scores.exists():
            similar_avg = similar_scores.aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # Recommandations basées sur la comparaison
    recommendations = []
    if student_avg < class_avg - 10:
        recommendations.append(f"Votre moyenne ({student_avg:.1f}%) est inférieure à la moyenne de classe ({class_avg:.1f}%).")
        recommendations.append("Parmi les étudiants avec votre profil, 72% révisent 20 min/jour de plus.")
    
    context = {
        'student': student,
        'student_avg': round(student_avg, 2),
        'class_avg': round(class_avg, 2),
        'top_10_avg': round(top_10_avg, 2),
        'similar_avg': round(similar_avg, 2),
        'student_history': student_history,
        'recommendations': recommendations,
    }
    return render(request, 'dashboard/intelligent_benchmarking.html', context)


@login_required
@user_passes_test(is_admin)
def ai_dashboard(request):
    """Tableau de bord IA avec alertes automatiques"""
    # Génération des alertes
    alerts_data = generate_ai_alerts()
    
    # Création des alertes en base
    for alert_data in alerts_data:
        alert, created = AIAlert.objects.get_or_create(
            alert_type=alert_data['type'],
            severity=alert_data['severity'],
            title=alert_data['title'],
            defaults={
                'message': alert_data['message'],
                'metadata': {'auto_generated': True}
            }
        )
        if created and 'students' in alert_data:
            alert.affected_students.set(alert_data['students'])
    
    # Récupération des alertes non lues
    unread_alerts = AIAlert.objects.filter(is_read=False).order_by('-created_at')
    
    # Classification des étudiants
    all_students = Student.objects.all()
    classifications = []
    for student in all_students:
        classification_data = classify_student(student)
        classification, _ = StudentClassification.objects.update_or_create(
            student=student,
            defaults={
                'category': classification_data['category'],
                'risk_score': classification_data['risk_score'],
                'explanation': classification_data['explanation'],
                'key_factors': classification_data['key_factors'],
                'confidence': classification_data['confidence']
            }
        )
        classifications.append(classification)
    
    # Statistiques
    stats = {
        'total_students': all_students.count(),
        'performers': StudentClassification.objects.filter(category='performer').count(),
        'fragile': StudentClassification.objects.filter(category='fragile').count(),
        'high_risk': StudentClassification.objects.filter(category='high_risk').count(),
        'unread_alerts': unread_alerts.count(),
    }
    
    context = {
        'alerts': unread_alerts[:10],
        'classifications': classifications[:20],
        'stats': stats,
    }
    return render(request, 'dashboard/ai_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def mark_alert_read(request, alert_id):
    """Marquer une alerte comme lue"""
    alert = get_object_or_404(AIAlert, id=alert_id)
    alert.is_read = True
    alert.save()
    messages.success(request, 'Alerte marquée comme lue.')
    return redirect('dashboard:ai_dashboard')


@login_required
@user_passes_test(is_admin)
def student_classifications(request):
    """Vue détaillée des classifications"""
    classifications = StudentClassification.objects.all().order_by('-risk_score')
    
    # Filtres
    category_filter = request.GET.get('category', '')
    if category_filter:
        classifications = classifications.filter(category=category_filter)
    
    context = {
        'classifications': classifications,
        'current_filter': category_filter,
    }
    return render(request, 'dashboard/student_classifications.html', context)


@login_required
@user_passes_test(is_admin)
def absenteeism_predictions(request):
    """Prédictions d'absentéisme"""
    # Prédictions pour les 7 prochains jours
    predictions_data = predict_absenteeism(days_ahead=7)
    
    # Sauvegarde
    for pred_data in predictions_data:
        AbsenteeismPrediction.objects.update_or_create(
            student=pred_data['student'],
            predicted_date=pred_data['date'],
            defaults={
                'probability': pred_data['probability'],
                'factors': pred_data['factors']
            }
        )
    
    # Récupération des prédictions
    predictions = AbsenteeismPrediction.objects.filter(
        predicted_date__gte=timezone.now().date()
    ).order_by('predicted_date', '-probability')[:50]
    
    # Groupement par date
    predictions_by_date = {}
    for pred in predictions:
        date_str = pred.predicted_date.strftime('%Y-%m-%d')
        if date_str not in predictions_by_date:
            predictions_by_date[date_str] = []
        predictions_by_date[date_str].append(pred)
    
    context = {
        'predictions': predictions,
        'predictions_by_date': predictions_by_date,
    }
    return render(request, 'dashboard/absenteeism_predictions.html', context)


@login_required
@user_passes_test(is_admin)
def intervention_suggestions(request):
    """Suggestions d'interventions"""
    # Génération des suggestions pour tous les étudiants à risque
    high_risk_students = StudentClassification.objects.filter(
        category__in=['fragile', 'high_risk']
    ).values_list('student', flat=True)
    
    for student_id in high_risk_students:
        student = Student.objects.get(id=student_id)
        suggestions_data = generate_intervention_suggestions(student)
        
        for sug_data in suggestions_data:
            InterventionSuggestion.objects.get_or_create(
                student=student,
                intervention_type=sug_data['type'],
                status='pending',
                defaults={
                    'priority': sug_data['priority'],
                    'reason': sug_data['reason'],
                    'suggested_date': sug_data.get('suggested_date')
                }
            )
    
    # Récupération des suggestions
    suggestions = InterventionSuggestion.objects.filter(
        status='pending'
    ).order_by('-priority', '-created_at')
    
    # Filtres
    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        suggestions = suggestions.filter(priority=priority_filter)
    
    context = {
        'suggestions': suggestions,
        'current_filter': priority_filter,
    }
    return render(request, 'dashboard/intervention_suggestions.html', context)


@login_required
@user_passes_test(is_admin)
def approve_intervention(request, intervention_id):
    """Approuver une intervention"""
    intervention = get_object_or_404(InterventionSuggestion, id=intervention_id)
    
    if request.method == 'POST':
        intervention.status = 'approved'
        intervention.approved_by = request.user
        intervention.approved_at = timezone.now()
        intervention.save()
        messages.success(request, 'Intervention approuvée.')
    
    return redirect('dashboard:intervention_suggestions')


@login_required
@user_passes_test(is_admin)
def reject_intervention(request, intervention_id):
    """Rejeter une intervention"""
    intervention = get_object_or_404(InterventionSuggestion, id=intervention_id)
    
    if request.method == 'POST':
        intervention.status = 'rejected'
        intervention.save()
        messages.success(request, 'Intervention rejetée.')
    
    return redirect('dashboard:intervention_suggestions')


# ========== NOUVELLES FONCTIONNALITÉS : RECOMMANDATION, SIMULATION, QUIZ ==========

@login_required
def course_recommendations(request):
    """Recommandations de cours style Netflix"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    # Algorithme à utiliser
    algorithm = request.GET.get('algorithm', 'hybrid')  # hybrid, knn, content_based
    
    if algorithm == 'knn':
        recommendations = knn_recommend_courses(student, k=5)
        recommendations_list = []
        for rec in recommendations:
            # Chercher ou créer un cours
            course, _ = Course.objects.get_or_create(
                title=rec['course_name'],
                defaults={
                    'subject': Subject.objects.first() or Subject.objects.create(name='Général'),
                    'description': f"Cours recommandé basé sur la similarité avec d'autres étudiants"
                }
            )
            recommendations_list.append({
                'course': course,
                'score': rec['score'],
                'reason': rec['reason'],
                'algorithm': 'KNN - Collaborative Filtering'
            })
    elif algorithm == 'content_based':
        recommendations = content_based_recommend_exercises(student, limit=10)
        recommendations_list = []
        for rec in recommendations:
            recommendations_list.append({
                'exercise': rec['exercise'],
                'score': rec['score'],
                'reason': rec['reason'],
                'algorithm': 'Content-Based'
            })
    else:  # hybrid
        recommendations = hybrid_recommend(student, limit=15)
        recommendations_list = recommendations
    
    context = {
        'student': student,
        'recommendations': recommendations_list,
        'current_algorithm': algorithm,
    }
    return render(request, 'dashboard/course_recommendations.html', context)


@login_required
@user_passes_test(is_admin)
def academic_simulation(request):
    """Simulation académique pour évaluer l'impact de changements"""
    students = Student.objects.all()
    
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        simulation_type = request.POST.get('simulation_type')
        parameters = {}
        
        if simulation_type == 'study_hours_increase':
            parameters['hours'] = float(request.POST.get('hours', 5))
        elif simulation_type == 'intervention':
            parameters['type'] = request.POST.get('intervention_type', 'support')
        
        if student_id:
            student = get_object_or_404(Student, id=student_id)
            predicted_impact = simulate_academic_change(student, simulation_type, parameters)
            
            # Sauvegarder la simulation
            simulation = AcademicSimulation.objects.create(
                student=student,
                simulation_type=simulation_type,
                parameters=parameters,
                predicted_impact=predicted_impact,
                confidence=predicted_impact.get('confidence', 70)
            )
            
            messages.success(request, 'Simulation créée avec succès!')
            return redirect('dashboard:academic_simulation')
    
    # Simulations récentes
    recent_simulations = AcademicSimulation.objects.all().order_by('-created_at')[:10]
    
    context = {
        'students': students,
        'recent_simulations': recent_simulations,
    }
    return render(request, 'dashboard/academic_simulation.html', context)


@login_required
def generate_quiz(request):
    """Génération automatique de quiz"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    subjects = Subject.objects.all()
    
    if request.method == 'POST':
        subject_id = request.POST.get('subject_id')
        difficulty = request.POST.get('difficulty', 'medium')
        num_questions = int(request.POST.get('num_questions', 10))
        chapters = request.POST.get('chapters', '').split(',') if request.POST.get('chapters') else None
        
        subject = get_object_or_404(Subject, id=subject_id)
        
        # Générer les questions
        questions = generate_quiz_questions(subject, difficulty, num_questions, chapters)
        
        # Créer le quiz
        quiz = GeneratedQuiz.objects.create(
            student=student,
            subject=subject,
            title=f"Quiz {subject.name} - {difficulty}",
            questions=questions,
            difficulty=difficulty,
            total_questions=len(questions),
            generated_by='ai'
        )
        
        messages.success(request, f'Quiz généré avec succès! ({len(questions)} questions)')
        return redirect('dashboard:view_quiz', quiz_id=quiz.id)
    
    # Quiz générés précédemment
    previous_quizzes = GeneratedQuiz.objects.filter(student=student).order_by('-created_at')[:10]
    
    context = {
        'student': student,
        'subjects': subjects,
        'previous_quizzes': previous_quizzes,
    }
    return render(request, 'dashboard/generate_quiz.html', context)


@login_required
def view_quiz(request, quiz_id):
    """Voir un quiz généré"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Profil étudiant non trouvé.')
        return redirect('dashboard:home')
    
    quiz = get_object_or_404(GeneratedQuiz, id=quiz_id, student=student)
    
    context = {
        'student': student,
        'quiz': quiz,
    }
    return render(request, 'dashboard/view_quiz.html', context)


@login_required
@require_http_methods(["POST"])
def submit_quiz_answer(request, quiz_id):
    """Soumettre une réponse à un quiz"""
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Profil étudiant non trouvé'}, status=400)
    
    quiz = get_object_or_404(GeneratedQuiz, id=quiz_id, student=student)
    
    question_index = int(request.POST.get('question_index', 0))
    answer = request.POST.get('answer', '')
    
    if question_index < len(quiz.questions):
        question = quiz.questions[question_index]
        is_correct = answer.lower().strip() == question.get('correct_answer', '').lower().strip()
        
        return JsonResponse({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': question.get('correct_answer', ''),
            'explanation': question.get('explanation', '')
        })
    
    return JsonResponse({'error': 'Question invalide'}, status=400)

