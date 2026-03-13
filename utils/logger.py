"""
Gestionnaire de logs centralisé — Health InsurTech
"""
import logging
import os
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

def _get_logger(name: str, filename: str, level=logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    fh = logging.FileHandler(LOG_DIR / filename, encoding="utf-8")
    fh.setLevel(level)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger

# Deux loggers distincts
app_logger = _get_logger("app", "app.log")
access_logger = _get_logger("access", "access.log")


def log_access(username: str, action: str, details: str = ""):
    """Enregistre un accès utilisateur."""
    access_logger.info(f"USER={username} | ACTION={action} | {details}")


def log_event(message: str, level: str = "info"):
    """Enregistre un événement applicatif."""
    getattr(app_logger, level.lower(), app_logger.info)(message)


def log_prediction(username: str, inputs: dict, prediction: float):
    """Enregistre chaque prédiction effectuée."""
    app_logger.info(
        f"PREDICTION | USER={username} | "
        f"age={inputs.get('age')} bmi={inputs.get('bmi')} "
        f"fumeur={inputs.get('fumeur')} enfants={inputs.get('enfants')} "
        f"=> {prediction:.2f} EUR"
    )
