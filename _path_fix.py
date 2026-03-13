"""
Correctif de chemin pour Windows — doit être importé avant tout module local.
Assure que le dossier racine du projet est dans sys.path quelle que soit la façon
dont Streamlit lance le script (app.py ou pages/xxx.py).
"""
import sys
from pathlib import Path

def ensure_root_in_path():
    """Ajoute la racine du projet dans sys.path si absente."""
    # On remonte jusqu'à trouver app.py (= racine du projet)
    current = Path(__file__).resolve()
    for parent in [current.parent, current.parent.parent, current.parent.parent.parent]:
        if (parent / "app.py").exists():
            root_str = str(parent)
            if root_str not in sys.path:
                sys.path.insert(0, root_str)
            return parent
    return current.parent

PROJECT_ROOT = ensure_root_in_path()
