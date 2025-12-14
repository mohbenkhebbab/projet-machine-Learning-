import random

import pandas as pd
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

# IMPORTANT : on importe via le nom d'app Django "dashboard" (présent dans INSTALLED_APPS)
from dashboard.models import ExamScore, StudyHours, Student
from dashboard.ml_pipeline import DATASET_PATH


class Command(BaseCommand):
    help = (
        "Importe le dataset StudentPerformanceFactors dans la base (Users, Students, "
        "ExamScore, StudyHours)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=200,
            help="Nombre d'étudiants à créer (par défaut 200)",
        )

    def handle(self, *args, **options):
        limit = options["limit"]
        if DATASET_PATH.suffix.lower() in {".xls", ".xlsx"}:
            df = pd.read_excel(DATASET_PATH)
        else:
            df = pd.read_csv(DATASET_PATH)
        df = df.head(limit)

        motivation_map = {"Low": 40, "Medium": 70, "High": 90}

        created = 0
        for idx, row in df.iterrows():
            student_id = f"SPF-{idx + 1:04d}"
            username = f"spf_{idx + 1:04d}"

            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": "Dataset",
                    "last_name": f"Student {idx + 1}",
                    "email": f"{username}@dataset.local",
                },
            )

            gender = row.get("Gender", "Male")
            gender_short = "M" if str(gender).lower().startswith("m") else "F"

            age = random.randint(16, 22)
            socioeconomic_status = "Medium"
            if row.get("Family_Income") == "High":
                socioeconomic_status = "High"
            elif row.get("Family_Income") == "Low":
                socioeconomic_status = "Low"

            student, _ = Student.objects.update_or_create(
                student_id=student_id,
                defaults={
                    "user": user,
                    "age": age,
                    "gender": gender_short,
                    "previous_gpa": float(row.get("Previous_Scores", 60)) / 25,
                    "socioeconomic_status": socioeconomic_status,
                    "parent_education": row.get(
                        "Parental_Education_Level", "High School"
                    ),
                    "internet_access": row.get("Internet_Access", "Yes") == "Yes",
                    "extracurricular": row.get("Extracurricular_Activities", "No")
                    == "Yes",
                },
            )

            assignment_score = float(row.get("Previous_Scores", 60))
            midterm_score = float(row.get("Attendance", 70))
            motivation_score = motivation_map.get(row.get("Motivation_Level", "Medium"), 70)

            ExamScore.objects.update_or_create(
                student=student,
                exam_name="StudentPerformanceFactors",
                defaults={
                    "assignment_score": max(0, min(100, assignment_score)),
                    "midterm_score": max(0, min(100, midterm_score)),
                    "project_score": max(0, min(100, motivation_score)),
                    "participation": motivation_score,
                    "final_score": max(0, min(100, float(row.get("Exam_Score", 60)))),
                },
            )

            StudyHours.objects.update_or_create(
                student=student,
                date=timezone.now().date(),
                defaults={
                    "hours": max(0, min(24, float(row.get("Hours_Studied", 10)))),
                    "subject": "Dataset Import",
                },
            )

            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"{created} étudiants importés depuis {DATASET_PATH.name}"
            )
        )

