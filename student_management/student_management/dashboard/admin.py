from django.contrib import admin
from .models import (
    Student, ExamScore, Attendance, Schedule, StudyHours, PomodoroSession, StudyGoal,
    Badge, StudentBadge, Note, PerformancePrediction, EmotionalAnalysis, StudentClassification,
    AbsenteeismPrediction, InterventionSuggestion, AIAlert, ChatMessage, AdvancedPerformancePrediction,
    Subject, Course, Exercise, CourseRecommendation, ExerciseRecommendation,
    AcademicSimulation, GeneratedQuiz, StudentExerciseAttempt
)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'age', 'gender', 'previous_gpa']
    list_filter = ['gender', 'socioeconomic_status']
    search_fields = ['student_id', 'user__username', 'user__email']


@admin.register(ExamScore)
class ExamScoreAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam_name', 'final_score', 'date_created']
    list_filter = ['date_created']
    search_fields = ['student__student_id', 'exam_name']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'present']
    list_filter = ['date', 'present']
    search_fields = ['student__student_id']


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'start_time', 'end_time', 'created_by']
    list_filter = ['start_time', 'created_by']
    search_fields = ['student__student_id', 'title']


@admin.register(StudyHours)
class StudyHoursAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'hours', 'subject']
    list_filter = ['date']
    search_fields = ['student__student_id', 'subject']


@admin.register(PomodoroSession)
class PomodoroSessionAdmin(admin.ModelAdmin):
    list_display = ['student', 'start_time', 'duration', 'completed', 'subject']
    list_filter = ['start_time', 'completed']
    search_fields = ['student__student_id', 'subject']


@admin.register(StudyGoal)
class StudyGoalAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'target_hours', 'current_hours', 'progress_percentage', 'completed', 'deadline']
    list_filter = ['completed', 'deadline', 'created_at']
    search_fields = ['student__student_id', 'title']


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color', 'criteria']
    search_fields = ['name', 'description']


@admin.register(StudentBadge)
class StudentBadgeAdmin(admin.ModelAdmin):
    list_display = ['student', 'badge', 'earned_at']
    list_filter = ['earned_at', 'badge']
    search_fields = ['student__student_id', 'badge__name']


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'priority', 'is_completed', 'reminder_date', 'created_at']
    list_filter = ['priority', 'is_completed', 'created_at']
    search_fields = ['student__student_id', 'title', 'content']


@admin.register(PerformancePrediction)
class PerformancePredictionAdmin(admin.ModelAdmin):
    list_display = ['student', 'predicted_score', 'confidence', 'created_at']
    list_filter = ['created_at']
    search_fields = ['student__student_id']


@admin.register(EmotionalAnalysis)
class EmotionalAnalysisAdmin(admin.ModelAdmin):
    list_display = ['student', 'sentiment_score', 'created_at']
    list_filter = ['created_at']
    search_fields = ['student__student_id', 'message']


@admin.register(StudentClassification)
class StudentClassificationAdmin(admin.ModelAdmin):
    list_display = ['student', 'category', 'risk_score', 'confidence', 'updated_at']
    list_filter = ['category', 'updated_at']
    search_fields = ['student__student_id']


@admin.register(AbsenteeismPrediction)
class AbsenteeismPredictionAdmin(admin.ModelAdmin):
    list_display = ['student', 'predicted_date', 'probability', 'created_at']
    list_filter = ['predicted_date', 'created_at']
    search_fields = ['student__student_id']


@admin.register(InterventionSuggestion)
class InterventionSuggestionAdmin(admin.ModelAdmin):
    list_display = ['student', 'intervention_type', 'priority', 'status', 'created_at']
    list_filter = ['intervention_type', 'priority', 'status', 'created_at']
    search_fields = ['student__student_id', 'reason']


@admin.register(AIAlert)
class AIAlertAdmin(admin.ModelAdmin):
    list_display = ['alert_type', 'severity', 'title', 'is_read', 'created_at']
    list_filter = ['alert_type', 'severity', 'is_read', 'created_at']
    search_fields = ['title', 'message']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['student', 'message_type', 'subject', 'created_at']
    list_filter = ['message_type', 'created_at']
    search_fields = ['student__student_id', 'user_message', 'ai_response']


@admin.register(AdvancedPerformancePrediction)
class AdvancedPerformancePredictionAdmin(admin.ModelAdmin):
    list_display = ['student', 'predicted_exam_score', 'dropout_risk', 'confidence', 'created_at']
    list_filter = ['created_at']
    search_fields = ['student__student_id']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'difficulty_level', 'created_at']
    list_filter = ['difficulty_level', 'created_at']
    search_fields = ['name', 'description']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'difficulty', 'created_at']
    list_filter = ['subject', 'difficulty', 'created_at']
    search_fields = ['title', 'description']


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'exercise_type', 'difficulty', 'created_at']
    list_filter = ['subject', 'exercise_type', 'difficulty', 'created_at']
    search_fields = ['title', 'question']


@admin.register(CourseRecommendation)
class CourseRecommendationAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'recommendation_score', 'algorithm_used', 'created_at']
    list_filter = ['algorithm_used', 'created_at']
    search_fields = ['student__student_id', 'course__title']


@admin.register(ExerciseRecommendation)
class ExerciseRecommendationAdmin(admin.ModelAdmin):
    list_display = ['student', 'exercise', 'recommendation_score', 'algorithm_used', 'created_at']
    list_filter = ['algorithm_used', 'created_at']
    search_fields = ['student__student_id', 'exercise__title']


@admin.register(AcademicSimulation)
class AcademicSimulationAdmin(admin.ModelAdmin):
    list_display = ['student', 'simulation_type', 'confidence', 'created_at']
    list_filter = ['simulation_type', 'created_at']
    search_fields = ['student__student_id']


@admin.register(GeneratedQuiz)
class GeneratedQuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'student', 'difficulty', 'total_questions', 'created_at']
    list_filter = ['subject', 'difficulty', 'created_at']
    search_fields = ['title', 'subject__name']


@admin.register(StudentExerciseAttempt)
class StudentExerciseAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'exercise', 'is_correct', 'score', 'created_at']
    list_filter = ['is_correct', 'created_at']
    search_fields = ['student__student_id', 'exercise__title']

