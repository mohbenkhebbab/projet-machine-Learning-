from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Student(models.Model):
    """Modèle pour les étudiants"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    age = models.IntegerField(validators=[MinValueValidator(16), MaxValueValidator(100)])
    gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female')])
    previous_gpa = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(4.0)], default=0.0)
    socioeconomic_status = models.CharField(max_length=20, choices=[
        ('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')
    ], default='Medium')
    parent_education = models.CharField(max_length=50, default='High School')
    internet_access = models.BooleanField(default=True)
    extracurricular = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.student_id})"


class ExamScore(models.Model):
    """Modèle pour les scores d'examens"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exam_scores')
    exam_name = models.CharField(max_length=100)
    assignment_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    midterm_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    project_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    final_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    participation = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    date_created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date_created']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.exam_name}"


class Attendance(models.Model):
    """Modèle pour la présence"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    present = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['student', 'date']
    
    def __str__(self):
        status = "Present" if self.present else "Absent"
        return f"{self.student.student_id} - {self.date} - {status}"


class Schedule(models.Model):
    """Modèle pour les créneaux horaires"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='schedules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_schedules')
    date_created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['start_time']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.title}"


class StudyHours(models.Model):
    """Modèle pour les heures d'étude"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='study_hours_records')
    date = models.DateField()
    hours = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(24)], default=0)
    subject = models.CharField(max_length=100, blank=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.date} - {self.hours}h"


class PomodoroSession(models.Model):
    """Modèle pour les sessions Pomodoro"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='pomodoro_sessions')
    start_time = models.DateTimeField(auto_now_add=True)
    duration = models.IntegerField(default=25, help_text="Durée en minutes")
    completed = models.BooleanField(default=False)
    subject = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-start_time']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.start_time} - {self.duration}min"


class StudyGoal(models.Model):
    """Modèle pour les objectifs d'étude"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='study_goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_hours = models.FloatField(validators=[MinValueValidator(0)], default=0)
    current_hours = models.FloatField(default=0)
    deadline = models.DateField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.title}"
    
    @property
    def progress_percentage(self):
        if self.target_hours == 0:
            return 0
        return min(100, (self.current_hours / self.target_hours) * 100)


class Badge(models.Model):
    """Modèle pour les badges de gamification"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='bi-trophy', help_text="Bootstrap icon class")
    color = models.CharField(max_length=20, default='primary', help_text="Bootstrap color class")
    criteria = models.CharField(max_length=200, help_text="Critères pour obtenir ce badge")
    
    def __str__(self):
        return self.name


class StudentBadge(models.Model):
    """Association entre étudiant et badge"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['student', 'badge']
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.badge.name}"


class Note(models.Model):
    """Modèle pour les notes/rappels personnels"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    content = models.TextField()
    reminder_date = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    priority = models.CharField(max_length=10, choices=[
        ('low', 'Basse'),
        ('medium', 'Moyenne'),
        ('high', 'Haute')
    ], default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.title}"


class PerformancePrediction(models.Model):
    """Modèle pour stocker les prédictions de performance"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='predictions')
    predicted_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    confidence = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], help_text="Niveau de confiance en %")
    factors = models.JSONField(default=dict, help_text="Facteurs influençant la prédiction")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - Prédiction: {self.predicted_score}%"


class EmotionalAnalysis(models.Model):
    """Modèle pour l'analyse émotionnelle des messages étudiants"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='emotional_analyses')
    message = models.TextField()
    emotions = models.JSONField(default=dict, help_text="Émotions détectées (stress, motivation, etc.)")
    sentiment_score = models.FloatField(default=0, help_text="Score de sentiment (-1 à 1)")
    detected_issues = models.JSONField(default=list, help_text="Problèmes détectés")
    ai_response = models.TextField(help_text="Réponse du coach IA")
    action_plan = models.JSONField(default=dict, help_text="Plan d'action suggéré")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class StudentClassification(models.Model):
    """Classification automatique des étudiants par IA"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='classifications')
    category = models.CharField(max_length=20, choices=[
        ('performer', '⭐ Élève Performant'),
        ('fragile', '⚠️ Élève Fragile'),
        ('high_risk', '🔥 Élève à Haut Risque')
    ])
    risk_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], help_text="Score de risque (0-100)")
    explanation = models.TextField(help_text="Explication IA (SHAP-like)")
    key_factors = models.JSONField(default=dict, help_text="Facteurs clés identifiés")
    confidence = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-risk_score', '-created_at']
        unique_together = ['student']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.get_category_display()}"


class AbsenteeismPrediction(models.Model):
    """Prédiction d'absentéisme"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='absenteeism_predictions', null=True, blank=True)
    predicted_date = models.DateField()
    probability = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], help_text="Probabilité d'absence en %")
    factors = models.JSONField(default=dict, help_text="Facteurs influençant la prédiction")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['predicted_date', '-probability']
    
    def __str__(self):
        if self.student:
            return f"{self.student.student_id} - {self.predicted_date} ({self.probability}%)"
        return f"Groupe - {self.predicted_date} ({self.probability}%)"


class InterventionSuggestion(models.Model):
    """Suggestions d'interventions par IA"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='intervention_suggestions', null=True, blank=True)
    intervention_type = models.CharField(max_length=50, choices=[
        ('parent_call', 'Appel aux Parents'),
        ('support_session', 'Séance de Soutien'),
        ('revision_plan', 'Plan de Révision Personnalisé'),
        ('counselor_meeting', 'Rencontre avec Conseiller'),
        ('study_group', 'Groupe d\'Étude'),
        ('motivation_session', 'Session de Motivation')
    ])
    priority = models.CharField(max_length=10, choices=[
        ('low', 'Basse'),
        ('medium', 'Moyenne'),
        ('high', 'Haute'),
        ('urgent', 'Urgente')
    ], default='medium')
    reason = models.TextField(help_text="Raison de la suggestion")
    suggested_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'En Attente'),
        ('approved', 'Approuvée'),
        ('rejected', 'Rejetée'),
        ('completed', 'Complétée')
    ], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_interventions')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-priority', '-created_at']
    
    def __str__(self):
        if self.student:
            return f"{self.student.student_id} - {self.get_intervention_type_display()}"
        return f"Groupe - {self.get_intervention_type_display()}"


class AIAlert(models.Model):
    """Alertes automatiques générées par l'IA"""
    alert_type = models.CharField(max_length=50, choices=[
        ('failure_risk', 'Risque d\'Échec'),
        ('performance_drop', 'Baisse de Performance'),
        ('dropout_risk', 'Risque de Décrochage'),
        ('attendance_issue', 'Problème de Présence'),
        ('class_issue', 'Problème de Classe')
    ])
    severity = models.CharField(max_length=10, choices=[
        ('low', '🟡 Faible'),
        ('medium', '🟠 Moyenne'),
        ('high', '🔴 Élevée')
    ])
    title = models.CharField(max_length=200)
    message = models.TextField()
    affected_students = models.ManyToManyField(Student, blank=True, related_name='alerts')
    metadata = models.JSONField(default=dict, help_text="Données supplémentaires")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_alert_type_display()} - {self.title}"


class ChatMessage(models.Model):
    """Messages du chatbot éducatif"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='chat_messages', null=True, blank=True)
    user_message = models.TextField()
    ai_response = models.TextField()
    subject = models.CharField(max_length=100, blank=True, help_text="Matière concernée")
    message_type = models.CharField(max_length=20, choices=[
        ('question', 'Question'),
        ('explanation', 'Explication'),
        ('quiz', 'Quiz'),
        ('summary', 'Fiche de Révision'),
        ('example', 'Exemple')
    ], default='question')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id if self.student else 'Anonyme'} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class AdvancedPerformancePrediction(models.Model):
    """Prédiction avancée de performance avec risques"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='advanced_predictions')
    predicted_exam_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    dropout_risk = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], help_text="Risque de décrochage en %")
    failure_risk_subjects = models.JSONField(default=dict, help_text="Matières à risque d'échec")
    confidence = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    recommendations = models.JSONField(default=list, help_text="Recommandations personnalisées")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - Score: {self.predicted_exam_score}%, Risque: {self.dropout_risk}%"


class Subject(models.Model):
    """Modèle pour les matières/cours"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    difficulty_level = models.CharField(max_length=20, choices=[
        ('beginner', 'Débutant'),
        ('intermediate', 'Intermédiaire'),
        ('advanced', 'Avancé')
    ], default='intermediate')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Modèle pour les cours spécifiques"""
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='courses')
    title = models.CharField(max_length=200)
    description = models.TextField()
    chapters = models.JSONField(default=list, help_text="Liste des chapitres")
    difficulty = models.CharField(max_length=20, choices=[
        ('easy', 'Facile'),
        ('medium', 'Moyen'),
        ('hard', 'Difficile')
    ], default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.subject.name} - {self.title}"


class Exercise(models.Model):
    """Modèle pour les exercices"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exercises', null=True, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='exercises')
    title = models.CharField(max_length=200)
    question = models.TextField()
    solution = models.TextField()
    difficulty = models.CharField(max_length=20, choices=[
        ('easy', 'Facile'),
        ('medium', 'Moyen'),
        ('hard', 'Difficile')
    ], default='medium')
    exercise_type = models.CharField(max_length=50, choices=[
        ('multiple_choice', 'QCM'),
        ('short_answer', 'Réponse Courte'),
        ('essay', 'Dissertation'),
        ('calculation', 'Calcul'),
        ('code', 'Code')
    ], default='multiple_choice')
    tags = models.JSONField(default=list, help_text="Tags pour la recherche")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject.name} - {self.title}"


class CourseRecommendation(models.Model):
    """Recommandations de cours pour les étudiants"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='course_recommendations')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], help_text="Score de recommandation (0-100)")
    recommendation_reason = models.TextField(help_text="Raison de la recommandation")
    algorithm_used = models.CharField(max_length=50, choices=[
        ('knn', 'KNN - Collaborative Filtering'),
        ('content_based', 'Content-Based'),
        ('hybrid', 'Hybrid')
    ], default='knn')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recommendation_score', '-created_at']
        unique_together = ['student', 'course']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.course.title} ({self.recommendation_score}%)"


class ExerciseRecommendation(models.Model):
    """Recommandations d'exercices pour les étudiants"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exercise_recommendations')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    recommendation_reason = models.TextField()
    algorithm_used = models.CharField(max_length=50, default='knn')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recommendation_score', '-created_at']
        unique_together = ['student', 'exercise']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.exercise.title} ({self.recommendation_score}%)"


class AcademicSimulation(models.Model):
    """Simulations académiques pour évaluer l'impact de changements"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='simulations', null=True, blank=True)
    simulation_type = models.CharField(max_length=50, choices=[
        ('schedule_change', 'Changement d\'Horaires'),
        ('course_addition', 'Ajout de Cours'),
        ('intervention', 'Intervention'),
        ('study_hours_increase', 'Augmentation Heures d\'Étude')
    ])
    parameters = models.JSONField(default=dict, help_text="Paramètres de la simulation")
    predicted_impact = models.JSONField(default=dict, help_text="Impact prédit")
    confidence = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        if self.student:
            return f"{self.student.student_id} - {self.get_simulation_type_display()}"
        return f"Groupe - {self.get_simulation_type_display()}"


class GeneratedQuiz(models.Model):
    """Quiz générés automatiquement par IA"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='generated_quizzes', null=True, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='quizzes')
    title = models.CharField(max_length=200)
    questions = models.JSONField(default=list, help_text="Liste des questions générées")
    difficulty = models.CharField(max_length=20, choices=[
        ('easy', 'Facile'),
        ('medium', 'Moyen'),
        ('hard', 'Difficile')
    ], default='medium')
    total_questions = models.IntegerField(default=10)
    generated_by = models.CharField(max_length=50, default='ai', help_text="Méthode de génération")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject.name} - {self.title}"


class StudentExerciseAttempt(models.Model):
    """Tentatives d'exercices par les étudiants"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='exercise_attempts')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='attempts')
    answer = models.TextField()
    is_correct = models.BooleanField(default=False)
    score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=0)
    time_spent = models.IntegerField(default=0, help_text="Temps en secondes")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.exercise.title} ({self.score}%)"

