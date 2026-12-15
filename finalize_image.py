
from PIL import Image, ImageOps
from pathlib import Path

INPUT = Path("output/test_upscaled.png")
OUTPUT = Path("output/wallpaper_final.jpg")

TARGET_WIDTH = 1870
TARGET_HEIGHT = 4063

# Открываем исходное изображение
image = Image.open(INPUT).convert("RGB")

print("Исходный размер:", image.size)

# Масштабируем с сохранением пропорций
image = ImageOps.fit(
    image,
    (TARGET_WIDTH, TARGET_HEIGHT),
    method=Image.Resampling.LANCZOS,
    centering=(0.5, 0.5)
)

# Сохраняем JPEG
image.save(
    OUTPUT,
    format="JPEG",
    quality=95,
    optimize=True
)

# Проверяем результат
check = Image.open(OUTPUT)

assert check.size == (1870, 4063)
assert check.format == "JPEG"

print("\nФинальная обработка завершена!")
print("Размер:", check.size)
print("Формат:", check.format)
print("Вес файла:", round(OUTPUT.stat().st_size / 1024, 2), "KB")
print("Файл:", OUTPUT.resolve())
