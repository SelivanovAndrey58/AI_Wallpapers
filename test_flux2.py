import os
import base64
import requests

from io import BytesIO
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"

URL = f"https://api.cloudflare.com/client/v4/accounts/" f"{ACCOUNT_ID}/ai/run/{MODEL}"

if not ACCOUNT_ID or not API_TOKEN:
    raise ValueError("Проверь настройки .env")

prompt = (
    "A breathtaking cinematic fantasy landscape, "
    "an ancient Japanese temple surrounded by cherry blossoms, "
    "mountains in the background, misty morning atmosphere, "
    "soft golden sunlight, highly detailed environment, "
    "professional digital art, vertical smartphone wallpaper, "
    "beautiful composition, no text, no watermark"
)

headers = {"Authorization": f"Bearer {API_TOKEN}"}

# FLUX.2 использует multipart/form-data
payload = {"prompt": prompt, "width": "768", "height": "1664"}

print("Запускаем FLUX.2 Klein 4B...")

response = requests.post(URL, headers=headers, data=payload, timeout=240)

if not response.ok:
    raise RuntimeError(
        f"Ошибка API: {response.status_code}\n" f"{response.text[:2000]}"
    )

data = response.json()
image_base64 = data.get("result", {}).get("image")

if not image_base64:
    raise RuntimeError(f"В ответе нет изображения: {data}")

image_bytes = base64.b64decode(image_base64)

image = Image.open(BytesIO(image_bytes)).convert("RGB")

output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

image.save(output_dir / "test_flux2.jpg", format="JPEG", quality=95, optimize=True)

(output_dir / "test_flux2.txt").write_text(prompt, encoding="utf-8")

print("Генерация завершена!")
print("Размер изображения:", image.size)
print("Файл:", output_dir / "test_flux2.jpg")
