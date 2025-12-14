from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    
    # Admin views (utiliser 'dashboard-admin' pour éviter conflit avec Django admin)
    path('dashboard-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard-admin/algorithms/', views.algorithm_visualization, name='algorithm_visualization'),
    path('dashboard-admin/schedules/', views.manage_schedules, name='manage_schedules'),
    path('dashboard-admin/students/', views.student_management, name='student_management'),
    
    # Student views
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/scores/', views.student_scores, name='student_scores'),
    path('student/schedules/', views.student_schedules, name='student_schedules'),
    path('student/attendance/', views.student_attendance, name='student_attendance'),
    path('student/pomodoro/', views.pomodoro_timer, name='pomodoro_timer'),
    path('student/pomodoro/save/', views.save_pomodoro_session, name='save_pomodoro_session'),
    path('student/goals/', views.study_goals, name='study_goals'),
    path('student/goals/create/', views.create_study_goal, name='create_study_goal'),
    path('student/goals/<int:goal_id>/update/', views.update_study_goal, name='update_study_goal'),
    
    # Nouvelles fonctionnalités innovantes
    path('student/badges/', views.badges_and_achievements, name='badges'),
    path('student/notes/', views.notes_and_reminders, name='notes'),
    path('student/notes/<int:note_id>/update/', views.update_note, name='update_note'),
    path('student/predictions/', views.performance_predictions, name='predictions'),
    path('student/recommendations/', views.personalized_recommendations, name='recommendations'),
    path('student/peer-comparison/', views.peer_comparison, name='peer_comparison'),
    path('student/trends/', views.trends_analysis, name='trends'),
    
    # Nouvelles fonctionnalités IA
    path('student/emotional-coach/', views.emotional_coach, name='emotional_coach'),
    path('student/emotional-coach/analyze/', views.analyze_emotion, name='analyze_emotion'),
    path('student/advanced-predictions/', views.advanced_predictions, name='advanced_predictions'),
    path('student/chatbot/', views.educational_chatbot, name='chatbot'),
    path('student/chatbot/send/', views.chatbot_send_message, name='chatbot_send'),
    path('student/intelligent-benchmarking/', views.intelligent_benchmarking, name='intelligent_benchmarking'),
    
    # Admin IA
    path('dashboard-admin/ai/', views.ai_dashboard, name='ai_dashboard'),
    path('dashboard-admin/ai/alert/<int:alert_id>/read/', views.mark_alert_read, name='mark_alert_read'),
    path('dashboard-admin/ai/classifications/', views.student_classifications, name='student_classifications'),
    path('dashboard-admin/ai/absenteeism/', views.absenteeism_predictions, name='absenteeism_predictions'),
    path('dashboard-admin/ai/interventions/', views.intervention_suggestions, name='intervention_suggestions'),
    path('dashboard-admin/ai/interventions/<int:intervention_id>/approve/', views.approve_intervention, name='approve_intervention'),
    path('dashboard-admin/ai/interventions/<int:intervention_id>/reject/', views.reject_intervention, name='reject_intervention'),
    
    # Nouvelles fonctionnalités : Recommandation, Simulation, Quiz
    path('student/recommendations-courses/', views.course_recommendations, name='course_recommendations'),
    path('dashboard-admin/simulation/', views.academic_simulation, name='academic_simulation'),
    path('student/generate-quiz/', views.generate_quiz, name='generate_quiz'),
    path('student/quiz/<int:quiz_id>/', views.view_quiz, name='view_quiz'),
    path('student/quiz/<int:quiz_id>/submit/', views.submit_quiz_answer, name='submit_quiz_answer'),
]

