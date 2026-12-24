import sys
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(r"C:\Users\user\Desktop\Практика_новая")
REPORT_PATH = BASE_DIR / "Отчёт.txt"
STATE_PATH = BASE_DIR / "state.json"


def main(folder_arg):
    folder = BASE_DIR / folder_arg
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    if not folder.is_dir():
        with open(REPORT_PATH, "a", encoding="utf-8") as f:
            f.write(f"{now} — папка «{folder_arg}»\n")
            f.write(f"Папка не найдена: {folder}\n\n")
        return 3

    current = sorted(
        p.name for p in folder.iterdir()
        if p.is_file() and not p.name.startswith(".")
    )

    previous = None
    if STATE_PATH.exists():
        try:
            previous = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            previous = None

    lines = [f"{now} — папка «{folder_arg}»"]
    if previous is None:
        lines.append(f"Первая проверка. Файлов в папке: {len(current)}.")
    else:
        appeared = sorted(set(current) - set(previous))
        disappeared = sorted(set(previous) - set(current))
        if not appeared and not disappeared:
            lines.append("Ничего не изменилось.")
        else:
            if appeared:
                lines.append("Появились: " + ", ".join(appeared))
            if disappeared:
                lines.append("Исчезли: " + ", ".join(disappeared))

    with open(REPORT_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n\n")

    STATE_PATH.write_text(
        json.dumps(current, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(2)
    sys.exit(main(sys.argv[1]))