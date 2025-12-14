"""
Script CLI pour (ré)entraîner tous les modèles ML utilisés par l'interface
Django à partir du dataset StudentPerformanceFactors. Il s'appuie sur
`student_management.dashboard.ml_pipeline` afin que les métriques et
artefacts restent parfaitement alignés avec le tableau comparatif.
"""

from __future__ import annotations

import argparse
from typing import List

from student_management.dashboard.ml_pipeline import (
    RESULTS_JSON_PATH,
    available_classifiers,
    available_regressors,
    run_full_analysis,
)


def _choices(label: str, items: List[str]) -> str:
    return f"{label} disponibles : {', '.join(items)}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Analyse complète du dataset StudentPerformanceFactors avec "
            "sauvegarde des modèles, graphiques et métriques."
        )
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.8,
        help="Part du dataset utilisée pour l'entraînement (comprise entre 0.5 et 0.9).",
    )
    parser.add_argument(
        "--regressors",
        nargs="*",
        choices=available_regressors(),
        help=_choices("Régressions", available_regressors()),
    )
    parser.add_argument(
        "--classifiers",
        nargs="*",
        choices=available_classifiers(),
        help=_choices("Classifieurs", available_classifiers()),
    )

    args = parser.parse_args()

    print("=" * 80)
    print(" relance ML StudentPerformanceFactors ".upper().center(80, "="))
    print("=" * 80)
    print(f"Train ratio demandé : {args.train_ratio:.2f}")

    result = run_full_analysis(
        train_ratio=args.train_ratio,
        selected_regressors=args.regressors,
        selected_classifiers=args.classifiers,
    )

    print("\n--- Régression ---")
    for name, metrics in result.regression_metrics.items():
        print(
            f"{name:32s} | RMSE={metrics['RMSE']:.4f} | "
            f"RSE={metrics['RSE']:.4f} | R²={metrics['R2']:.4f}"
        )

    print("\n--- Classification ---")
    for name, metrics in result.classification_metrics.items():
        print(
            f"{name:32s} | ACC={metrics['Accuracy']:.4f} | "
            f"RECALL={metrics['Recall']:.4f} | F1={metrics['F1']:.4f}"
        )

    print("\nMeilleur modèle Régression :", result.best_regression or "Non calculé")
    print("Meilleur modèle Classification :", result.best_classification or "Non calculé")

    print(f"\nArtefacts disponibles dans : {RESULTS_JSON_PATH.parent}")
    print(f"Métriques exportées : {RESULTS_JSON_PATH}")
    print("Terminé ✅")


if __name__ == "__main__":
    main()

