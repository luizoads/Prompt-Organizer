"""Ponto de entrada: python main.py pedido.txt"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from prompt_organizer.main import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
