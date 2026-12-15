import subprocess
import shutil
import hashlib

import os
from dotenv import load_dotenv

from pathlib import Path

from PIL import Image, ImageOps

from prompts import generate_prompts, select_themes
from providers.cloudflare import generate_image
from logger import log_generation

load_dotenv()

# Настройки генерации
IMAGE_COUNT = 100

print("\n=== Настройки генерации обоев ===")

while True:
    try:
        IMAGE_COUNT = int(input("Количество изображений (по умолчанию 100): ") or "100")

        if IMAGE_COUNT <= 0:
            print("Количество должно быть больше нуля.")
            continue

        break

    except ValueError:
        print("Введите целое положительное число.")

SELECTED_THEMES = select_themes()

PROMPTS = generate_prompts(IMAGE_COUNT, SELECTED_THEMES)

print("\n=== Параметры генерации ===")
print(f"Всего изображений: {IMAGE_COUNT}")
print("Тематики:")

# Автоматическое распределение количества изображений по выбранным темам
base_count, remainder = divmod(IMAGE_COUNT, len(SELECTED_THEMES))

for index, theme in enumerate(SELECTED_THEMES):
    theme_count = base_count

    if index < remainder:
        theme_count += 1

    print(f"- {theme}: {theme_count} изображений")

OUTPUT_DIR = Path("output")
UPSCALE_EXE = Path("upscaler/realesrgan-ncnn-vulkan.exe")
GOOGLE_DRIVE_DIR = Path(
    os.getenv("GOOGLE_DRIVE_DIR", "G:/Мой диск/AI_Wallpapers/output")
)
GOOGLE_DRIVE_DIR.mkdir(parents=True, exist_ok=True)

TARGET_WIDTH = 1870
TARGET_HEIGHT = 4063

OUTPUT_DIR.mkdir(exist_ok=True)


def get_file_hash(file_path):
    """Возвращает SHA-256 файла."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def upscale_image(input_path, output_path):
    """Увеличение изображения через Real-ESRGAN."""

    command = [
        str(UPSCALE_EXE),
        "-i",
        str(input_path),
        "-o",
        str(output_path),
        "-n",
        "realesrgan-x4plus",
        "-s",
        "4",
        "-t",
        "256",
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Ошибка Real-ESRGAN:\n{result.stderr}")


def finalize_image(input_path, output_path):
    """Подгонка размера и сохранение JPEG."""

    with Image.open(input_path) as image:
        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (TARGET_WIDTH, TARGET_HEIGHT),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )

        image.save(output_path, format="JPEG", quality=95, optimize=True)

    with Image.open(output_path) as check:
        assert check.size == (TARGET_WIDTH, TARGET_HEIGHT)
        assert check.format == "JPEG"


def is_completed(final_path, prompt_path, image_id, theme, title, prompt):
    """Проверяет, можно ли пропустить уже готовое задание."""

    if not final_path.exists() or not prompt_path.exists():
        return False

    try:
        with Image.open(final_path) as image:
            is_valid = (
                image.size == (TARGET_WIDTH, TARGET_HEIGHT) and image.format == "JPEG"
            )
            image.verify()

        expected_prompt = (
            f"ID: {image_id:03d}\n"
            f"Theme: {theme}\n"
            f"Title: {title}\n\n"
            f"Prompt:\n{prompt}"
        )

        saved_prompt = prompt_path.read_text(encoding="utf-8")

        return is_valid and saved_prompt == expected_prompt

    except Exception as error:
        print(f"Не удалось проверить существующий результат: {error}")
        return False


def is_valid_image(image_path, expected_size, expected_format):
    """Проверяет существование, целостность, размер и формат изображения."""

    if not image_path.exists():
        return False

    try:
        with Image.open(image_path) as image:
            if image.size != expected_size:
                return False

            if image.format != expected_format:
                return False

            image.verify()

        return True

    except Exception:
        return False


def is_prompt_unchanged(prompt_path, image_id, theme, title, current_prompt):
    """Проверяет, соответствует ли сохранённый файл текущему заданию."""

    if not prompt_path.exists():
        return False

    try:
        saved_prompt = prompt_path.read_text(encoding="utf-8")

        expected_prompt = (
            f"ID: {image_id:03d}\n"
            f"Theme: {theme}\n"
            f"Title: {title}\n\n"
            f"Prompt:\n{current_prompt}"
        )

        return saved_prompt == expected_prompt

    except Exception:
        return False


successful = 0
skipped = 0
failed = 0

print(f"Всего заданий: {len(PROMPTS)}")

try:
    for item in PROMPTS:

        image_id = item["id"]
        theme = item["theme"]
        title = item["title"]
        prompt = item["prompt"]

        filename = f"{image_id:03d}"

        source_path = OUTPUT_DIR / f"{filename}_source.jpg"
        upscale_path = OUTPUT_DIR / f"{filename}_upscaled.png"
        final_path = OUTPUT_DIR / f"{filename}.jpg"
        prompt_path = OUTPUT_DIR / f"{filename}.txt"

        print("\n" + "=" * 50)
        print(f"Задание {image_id}/{len(PROMPTS)}")
        print(f"Тема: {theme}")
        print(f"Название: {title}")
        try:
            # Проверяем, не было ли это задание выполнено ранее.
            if is_completed(final_path, prompt_path, image_id, theme, title, prompt):
                print("Локальное изображение уже готово.")

                # Проверяем и восстанавливаем копии в Google Drive
                drive_path = GOOGLE_DRIVE_DIR / final_path.name
                drive_prompt_path = GOOGLE_DRIVE_DIR / prompt_path.name

                if not drive_path.exists() or get_file_hash(
                    drive_path
                ) != get_file_hash(final_path):
                    shutil.copy2(final_path, drive_path)
                    print("Изображение скопировано в Google Drive.")

                if not drive_prompt_path.exists() or drive_prompt_path.read_text(
                    encoding="utf-8"
                ) != prompt_path.read_text(encoding="utf-8"):
                    shutil.copy2(prompt_path, drive_prompt_path)
                    print("Промпт скопирован в Google Drive.")

                print("Пропускаем повторную генерацию.")

                log_generation(image_id, theme, title, "skipped")

                skipped += 1
                continue

            prompt_matches = is_prompt_unchanged(
                prompt_path, image_id, theme, title, prompt
            )

            if not prompt_matches:
                print("Промпт изменился или отсутствует. Удаляем старые файлы.")

                # Удаляем локальные изображения и старый промпт
                for path in (source_path, upscale_path, final_path, prompt_path):
                    if path.exists():
                        path.unlink()

                # Удаляем устаревшие копии из Google Drive
                drive_path = GOOGLE_DRIVE_DIR / final_path.name
                drive_prompt_path = GOOGLE_DRIVE_DIR / prompt_path.name

                for path in (drive_path, drive_prompt_path):
                    if path.exists():
                        path.unlink()
                        print("Удалён устаревший файл:", path.name)

            # Этап 1. Получаем исходное изображение
            if is_valid_image(source_path, (768, 1664), "JPEG"):
                print("1. Используем существующий исходник.")
            else:
                print("1. Генерируем изображение...")

                image = generate_image(prompt)

                image.save(source_path, format="JPEG", quality=95, optimize=True)

            # Этап 2. Увеличиваем изображение
            if is_valid_image(upscale_path, (3072, 6656), "PNG"):
                print("2. Используем существующее увеличенное изображение.")
            else:
                print("2. Увеличиваем через Real-ESRGAN...")

                upscale_image(source_path, upscale_path)

            # Этап 3. Создаём финальный JPEG
            if is_valid_image(final_path, (TARGET_WIDTH, TARGET_HEIGHT), "JPEG"):
                print("3. Финальное изображение уже готово.")
            else:
                print("3. Подготавливаем финальное изображение...")

                finalize_image(upscale_path, final_path)

            # Сохраняем метаданные и полный промпт
            prompt_text = (
                f"ID: {image_id:03d}\n"
                f"Theme: {theme}\n"
                f"Title: {title}\n\n"
                f"Prompt:\n{prompt}"
            )

            prompt_path.write_text(prompt_text, encoding="utf-8")

            print("Готово:", final_path)

            # Копируем изображение в Google Drive
            drive_path = GOOGLE_DRIVE_DIR / final_path.name
            shutil.copy2(final_path, drive_path)

            print("Скопировано в Google Drive:", drive_path)

            # Копируем промпт в Google Drive
            drive_prompt_path = GOOGLE_DRIVE_DIR / prompt_path.name
            shutil.copy2(prompt_path, drive_prompt_path)

            print("Промпт сохранён в Google Drive:", drive_prompt_path)

            log_generation(image_id, theme, title, "success")

            successful += 1

        except Exception as error:
            print("\nОШИБКА:", error)

            log_generation(image_id, theme, title, "failed", str(error))

            failed += 1
except KeyboardInterrupt:
    print("\n\nГенерация прервана пользователем (Ctrl+C).")
    print("Результаты уже обработанных заданий сохранены в журнале.")


print("\n" + "=" * 50)
print("ПАКЕТНАЯ ОБРАБОТКА ЗАВЕРШЕНА")
print("Успешно создано:", successful)
print("Пропущено:", skipped)
print("Ошибок:", failed)
print("Всего заданий:", len(PROMPTS))
