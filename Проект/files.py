import os
import sys

def print_file_contents(directory, max_size=10 * 1024 * 1024):
    """Обходит директорию рекурсивно и печатает имя и содержимое .py, .html и .css файлов."""
    for root, dirs, files in os.walk(directory):
        # не заходим в служебные папки (.git, venv и т.п.)
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        for name in files:
            if not name.lower().endswith('.py'):
                continue

            path = os.path.join(root, name)

            print(f"\n{'=' * 60}")
            print(f"ФАЙЛ: {path}")
            print('=' * 60)

            try:
                if os.path.getsize(path) > max_size:
                    print("[пропущен: слишком большой]")
                    continue

                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                print(content if content.strip() else "[пустой файл]")

            except PermissionError:
                print("[нет доступа]")
            except OSError as e:
                print(f"[ошибка чтения: {e}]")

if __name__ == '__main__':
    directory = sys.argv[1] if len(sys.argv) > 1 else '.'
    print_file_contents(directory)
