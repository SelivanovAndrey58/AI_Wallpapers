import random
from itertools import product

# Каталог тематик.
# Чтобы добавить собственную тему, достаточно добавить новый блок
# по аналогии с существующими: сцены, окружение и освещение.
#
# Альтернативный вариант: вместо автоматической сборки промптов
# можно хранить здесь готовые тексты вручную и выбирать их из списка.

THEMES = {
    "nature": {
        "scenes": [
            "Mountain lake",
            "Tropical waterfall",
            "Pine forest",
            "Ocean coastline",
            "Alpine meadow",
        ],
        "environments": [
            "surrounded by towering mountains",
            "hidden deep inside a dense forest",
            "with beautiful reflections on the water",
            "among dramatic natural cliffs",
            "with distant landscapes on the horizon",
        ],
        "lighting": [
            "soft morning sunlight",
            "warm golden hour lighting",
            "mysterious morning mist",
            "dramatic sunset light",
            "soft diffused daylight",
        ],
        "style": "photorealistic natural landscape",
    },
    "architecture": {
        "scenes": [
            "Futuristic city",
            "Modern skyscrapers",
            "Minimalist glass building",
            "Cyberpunk street",
            "Futuristic urban skyline",
        ],
        "environments": [
            "surrounded by elegant illuminated buildings",
            "with reflections on wet streets",
            "with impressive geometric architecture",
            "with distant skyscrapers on the horizon",
            "featuring clean modern architectural lines",
        ],
        "lighting": [
            "neon blue and purple lighting",
            "warm sunset illumination",
            "dramatic cinematic lighting",
            "soft evening light",
            "glowing city lights at night",
        ],
        "style": "highly detailed futuristic architectural photography",
    },
    "space": {
        "scenes": [
            "Colorful cosmic nebula",
            "A perfectly spherical alien planet, clearly visible against deep space",
            "Spiral galaxy",
            "Luminous planetary horizon",
            "Deep space star field",
        ],
        "environments": [
            "surrounded by countless distant stars",
            "with colorful clouds of cosmic gas",
            "near a mysterious distant galaxy",
            "isolated against a vast empty star field, with no other planets",
            "among vast clouds of interstellar dust",
        ],
        "lighting": [
            "rich violet and blue illumination",
            "soft golden cosmic light",
            "dramatic colorful nebula glow",
            "deep blue atmospheric lighting",
            "bright stellar illumination",
        ],
        "style": "cinematic highly detailed cosmic digital art",
    },
    "fantasy": {
        "scenes": [
            "Ancient fantasy castle",
            "Magical floating islands",
            "Enchanted forest",
            "Medieval mountain fortress",
            "Mystical ancient ruins",
        ],
        "environments": [
            "standing on a dramatic rocky cliff",
            "surrounded by mysterious mountains",
            "with waterfalls and floating islands",
            "hidden among ancient trees",
            "overlooking a vast magical valley",
        ],
        "lighting": [
            "magical golden sunset",
            "mysterious blue moonlight",
            "soft glowing magical light",
            "dramatic cinematic illumination",
            "warm sunrise atmosphere",
        ],
        "style": "epic fantasy concept art, highly detailed",
    },
    "minimalism": {
        "scenes": [
            "Minimalist sand dunes",
            "Abstract mountain landscape",
            "Quiet ocean horizon",
            "Minimalist desert landscape",
            "Smooth geometric hills",
        ],
        "environments": [
            "with elegant flowing curves",
            "with delicate natural shadows",
            "with clean geometric shapes",
            "with a spacious uncluttered composition",
            "with subtle layered landscape forms",
        ],
        "lighting": [
            "soft warm sunlight",
            "gentle morning light",
            "long delicate shadows",
            "warm golden hour lighting",
            "soft diffused daylight",
        ],
        "style": "minimalist elegant digital art",
    },
}

CUSTOM_THEMES = {
    "cars": {
        "scenes": [
            "Luxury sports car",
            "Classic vintage automobile",
            "Modern supercar",
            "Racing car",
            "Electric concept car",
        ],
        "environments": [
            "driving along a scenic mountain road",
            "parked on a modern city street",
            "surrounded by dramatic natural landscapes",
            "on a coastal highway",
            "in a futuristic automotive showroom",
        ],
        "lighting": [
            "cinematic golden hour lighting",
            "dramatic studio lighting",
            "neon reflections at night",
            "soft overcast daylight",
            "warm sunset illumination",
        ],
        "style": "high-end automotive photography, highly detailed",
    },
    "animals": {
        "scenes": [
            "Majestic wolf",
            "Wild tiger",
            "Red fox",
            "Bald eagle",
            "Snow leopard",
        ],
        "environments": [
            "in a dense natural forest",
            "in a snowy mountain landscape",
            "surrounded by lush green vegetation",
            "in its natural wildlife habitat",
            "against a dramatic natural background",
        ],
        "lighting": [
            "soft morning sunlight",
            "dramatic cinematic lighting",
            "warm golden hour light",
            "misty atmospheric lighting",
            "soft diffused daylight",
        ],
        "style": "photorealistic wildlife photography, highly detailed",
    },
    "technology": {
        "scenes": [
            "Futuristic computer workstation",
            "Advanced humanoid robot",
            "Modern electronic circuit board",
            "Futuristic technological laboratory",
            "Advanced artificial intelligence interface",
        ],
        "environments": [
            "inside a modern high-tech laboratory",
            "surrounded by glowing digital displays",
            "with intricate electronic components",
            "in a futuristic technological city",
            "against a dark minimalist background",
        ],
        "lighting": [
            "cool blue neon lighting",
            "dramatic cinematic illumination",
            "soft white studio lighting",
            "glowing purple and cyan light",
            "high contrast futuristic lighting",
        ],
        "style": "highly detailed futuristic technology photography",
    },
    "food": {
        "scenes": [
            "Fresh gourmet pizza",
            "Elegant chocolate dessert",
            "Colorful fresh fruit arrangement",
            "Traditional Italian pasta",
            "Gourmet burger",
        ],
        "environments": [
            "on a rustic wooden table",
            "in an elegant restaurant setting",
            "surrounded by fresh natural ingredients",
            "on a minimalist ceramic plate",
            "in a professional food photography studio",
        ],
        "lighting": [
            "soft natural window light",
            "warm cinematic lighting",
            "dramatic side lighting",
            "bright clean studio lighting",
            "gentle golden hour illumination",
        ],
        "style": "professional gourmet food photography, highly detailed",
    },
}


def select_themes():
    """Позволяет оставить стандартные темы или заменить некоторые из них."""

    selected_themes = list(THEMES.keys())

    print("\n=== Выбор тематик ===")
    print("Стандартный набор:")

    for index, theme in enumerate(selected_themes, start=1):
        print(f"{index}. {theme}")

    print("\n1 — Оставить стандартные темы")
    print("2 — Заменить одну или несколько тем")

    while True:
        choice = input("\nВаш выбор: ").strip()

        if choice == "1":
            return selected_themes

        if choice == "2":
            break

        print("Введите 1 или 2.")

    print("\nВведите номера тем, которые хотите заменить.")
    print("Например: 2, 4")

    while True:
        raw = input("Номера тем: ").strip()

        try:
            indices = [int(value.strip()) for value in raw.split(",")]

            if not indices:
                raise ValueError

            if len(indices) != len(set(indices)):
                print("Номера не должны повторяться.")
                continue

            if any(index < 1 or index > len(selected_themes) for index in indices):
                print("Укажите номера от 1 до 5.")
                continue

            break

        except ValueError:
            print("Введите номера через запятую, например: 2, 4.")

    all_themes = {**THEMES, **CUSTOM_THEMES}

    for index in indices:
        old_theme = selected_themes[index - 1]

        while True:
            new_theme = input(f"Чем заменить {old_theme}? ").strip().lower()

            if new_theme not in all_themes:
                print("Такая тема пока не поддерживается. Попробуйте другую.")
                continue

            if new_theme in selected_themes:
                print("Эта тема уже используется. Выберите другую.")
                continue

            selected_themes[index - 1] = new_theme
            break

    print("\nИтоговый набор тем:")

    for index, theme in enumerate(selected_themes, start=1):
        print(f"{index}. {theme}")

    return selected_themes


def generate_prompts(count, selected_themes=None):
    """Формирует заданное количество уникальных промптов."""

    if count <= 0:
        raise ValueError("Количество изображений должно быть больше нуля.")

    if selected_themes is None:
        selected_themes = list(THEMES.keys())

    if not selected_themes:
        raise ValueError("Не выбрана ни одна тема.")

    # Объединяем стандартные и дополнительные темы.
    all_themes = {**THEMES, **CUSTOM_THEMES}

    for theme in selected_themes:
        if theme not in all_themes:
            raise ValueError(f"Неизвестная тема: {theme}")

    result = []
    theme_indices = {theme: 0 for theme in selected_themes}
    combinations = {}

    # Создаём варианты сочетаний для каждой выбранной темы.
    for theme in selected_themes:
        data = all_themes[theme]

        variants = list(
            product(
                data["scenes"],
                data["environments"],
                data["lighting"],
            )
        )

        rng = random.Random(theme)
        rng.shuffle(variants)

        combinations[theme] = variants

    # Распределяем изображения между выбранными темами.
    for index in range(count):
        theme = selected_themes[index % len(selected_themes)]

        variant_index = theme_indices[theme]
        variants = combinations[theme]

        if variant_index >= len(variants):
            raise ValueError(f"Для темы {theme} недостаточно уникальных комбинаций.")

        scene, environment, lighting = variants[variant_index]
        theme_indices[theme] += 1

        data = all_themes[theme]

        prompt = (
            f"{scene}, {environment}, {lighting}, "
            f"{data['style']}, "
            "vertical smartphone wallpaper, "
            "no text, no watermark."
        )

        result.append(
            {
                "id": index + 1,
                "theme": theme,
                "title": scene,
                "prompt": prompt,
            }
        )

    return result


# Временная совместимость с текущим generate_batch.py.
# Позже заменим эту строку на пользовательские настройки запуска.

if __name__ == "__main__":
    selected_themes = select_themes()

    prompts = generate_prompts(10, selected_themes)

    print("\nСформированные задания:")

    for item in prompts:
        print(f'{item["id"]}. {item["theme"]}: ' f'{item["title"]}')
