import time
import os
import base64

import requests

from io import BytesIO
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"


def send_request_with_retry(url, headers, payload, max_attempts=3):
    """Отправляет запрос с повторными попытками при временных ошибках."""

    for attempt in range(1, max_attempts + 1):

        try:
            response = requests.post(url, headers=headers, data=payload, timeout=240)

            # Повторяем запрос при временных ошибках сервера
            # и ограничении частоты запросов.
            if response.status_code in (429, 500, 502, 503, 504):

                if attempt < max_attempts:
                    delay = 5 * attempt

                    print(
                        f"Временная ошибка HTTP {response.status_code}. "
                        f"Повтор через {delay} сек. "
                        f"Попытка {attempt}/{max_attempts}"
                    )

                    time.sleep(delay)
                    continue

            return response

        except requests.exceptions.RequestException as error:

            if attempt == max_attempts:
                raise

            delay = 5 * attempt

            print(
                f"Сетевая ошибка: {error}. "
                f"Повтор через {delay} сек. "
                f"Попытка {attempt}/{max_attempts}"
            )

            time.sleep(delay)

    raise RuntimeError("Не удалось выполнить запрос после повторных попыток.")


def generate_image(prompt, width=768, height=1664):
    """
    Генерирует изображение через Cloudflare FLUX.2 Klein 4B.
    Возвращает изображение PIL.Image.
    """

    if not ACCOUNT_ID or not API_TOKEN:
        raise ValueError("Проверь настройки .env")

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/" f"{ACCOUNT_ID}/ai/run/{MODEL}"
    )

    headers = {"Authorization": f"Bearer {API_TOKEN}"}

    payload = {"prompt": prompt, "width": str(width), "height": str(height)}

    print("Отправляем запрос в Cloudflare...")

    response = send_request_with_retry(url, headers, payload)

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

    return image
