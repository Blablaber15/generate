import urllib.parse
from pathlib import Path

import requests

from config import API_KEY_TG, API_KEY_POLI


headers = {"Authorization": f"Bearer {API_KEY_POLI}"} if API_KEY_POLI else {}


def generate_image(
    prompt: str,
    output_path: str = "generated_image.png",
) -> bytes:
    params = {
        "model": "flux",
        "width": 1024,
        "height": 1024,
        "nologo": "true",
    }

    encoded_prompt = urllib.parse.quote(prompt, safe="")
    url = f"https://gen.pollinations.ai/image/{encoded_prompt}"

    response = requests.get(url, params=params, headers=headers, timeout=60)
    response.raise_for_status()

    image_data = response.content
    image_path = Path(output_path)
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_bytes(image_data)

    return image_data


def generate_video(
    prompt: str,
    output_path: str = "generated_video.mp4",
) -> bytes:
    encoded_prompt = urllib.parse.quote(prompt, safe="")
    url = f"https://gen.pollinations.ai/video/{encoded_prompt}"
    params = {
        "model": "google/veo-3.1-fast",
        "duration": 5,
        "aspectRatio": "16:9",
        "audio": "true",
    }

    response = requests.get(url, params=params, headers=headers, timeout=600)
    if response.status_code == 402:
        raise RuntimeError("Недостаточно средств или видео недоступно для ключа Pollinations")
    if response.status_code == 401:
        raise RuntimeError("Ключ Pollinations недействителен")
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    if "video" not in content_type and not response.content.startswith(b"\x00\x00"):
        raise RuntimeError(f"Сервис не вернул видео: {content_type}")

    video_path = Path(output_path)
    video_path.parent.mkdir(parents=True, exist_ok=True)
    video_path.write_bytes(response.content)

    return response.content
