
import os
import base64
import requests

from io import BytesIO
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image

# Загружаем настройки
load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-1-schnell"

URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/ai/run/{MODEL}"
)

# Проверяем наличие ключей
if not ACCOUNT_ID or not API_TOKEN:
    raise ValueError("Не найдены настройки Cloudflare в файле .env")

# Промпт для первой генерации
prompt = (
    "A breathtaking cinematic view of a futuristic city "
    "floating above the clouds, golden sunset, "
    "ultra detailed architecture, atmospheric lighting, "
    "professional digital art, vertical wallpaper composition, "
    "no text, no watermark"
)

print("Отправляем запрос в Cloudflare...")
print("Модель:", MODEL)

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

payload = {
    "prompt": prompt,
    "steps": 4
}

# Отправляем запрос
response = requests.post(
    URL,
    headers=headers,
    json=payload,
    timeout=180
)

# Проверяем HTTP-ошибки
if not response.ok:
    raise RuntimeError(
        f"Ошибка Cloudflare: {response.status_code}\n"
        f"{response.text[:2000]}"
    )

# Получаем изображение
try:
    data = response.json()
    result = data.get("result")

    if isinstance(result, dict):
        image_base64 = result.get("image")
    else:
        image_base64 = result

    if not image_base64:
        raise ValueError(f"В ответе нет изображения: {data}")

    image_bytes = base64.b64decode(image_base64)

except (ValueError, KeyError) as error:
    raise RuntimeError(
        f"Не удалось обработать ответ API: {error}"
    )

# Открываем изображение
image = Image.open(BytesIO(image_bytes)).convert("RGB")

print("Изображение получено!")
print("Исходный размер:", image.size)

# Создаём папку результатов
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

# Сохраняем JPEG
output_path = output_dir / "test_wallpaper.jpg"

image.save(
    output_path,
    format="JPEG",
    quality=95,
    optimize=True
)

# Сохраняем использованный промпт
prompt_path = output_dir / "test_wallpaper.txt"
prompt_path.write_text(prompt, encoding="utf-8")

print("\nГенерация завершена!")
print("Изображение:", output_path.resolve())
print("Промпт:", prompt_path.resolve())
print("Итоговый размер:", Image.open(output_path).size)
