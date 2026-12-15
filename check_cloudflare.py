
import requests
from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

print("Проверка 1: доступность Cloudflare")

try:
    response = requests.get(
        "https://api.cloudflare.com",
        timeout=20
    )
    print("Статус:", response.status_code)
except Exception as error:
    print("Ошибка:", repr(error))


print("\nПроверка 2: доступность API и токена")

try:
    response = requests.get(
        "https://api.cloudflare.com/client/v4/user",
        headers={"Authorization": f"Bearer {TOKEN}"},
        timeout=20
    )
    print("Статус:", response.status_code)
    print("Ответ:", response.text[:500])
except Exception as error:
    print("Ошибка:", repr(error))
