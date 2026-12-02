import os
import sys


def get_script_path():
    """Localiza yt.ps1 tanto no projeto aberto quanto no executável empacotado."""
    if getattr(sys, "frozen", False):
        pasta_base = sys._MEIPASS
    else:
        pasta_base = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

    return os.path.join(pasta_base, "yt.ps1")
