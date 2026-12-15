
from pathlib import Path

from providers.cloudflare import generate_image
from prompts import PROMPTS


# Берём первый промпт из списка
item = PROMPTS[0]

print("Тема:", item["theme"])
print("Название:", item["title"])

image = generate_image(item["prompt"])

output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

image_path = output_dir / "provider_test.jpg"

image.save(
    image_path,
    format="JPEG",
    quality=95,
    optimize=True
)

(output_dir / "provider_test.txt").write_text(
    item["prompt"],
    encoding="utf-8"
)

print("\nГенерация завершена!")
print("Размер:", image.size)
print("Файл:", image_path.resolve())
