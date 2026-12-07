from yt_dlp import YoutubeDL
from Cookies import (
    carpeta_destino_cookies
)
import os

ruta_ffmpeg = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ffmpeg",
    "ffmpeg.exe"
)

url = "https://www.bilibili.com/video/BV1M9e36vEhv/"

USER_AGENT_CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"

if not os.path.isfile(ruta_ffmpeg):
    raise FileNotFoundError(f"No se encontró FFmpeg en: {ruta_ffmpeg}")

opciones = {
    "quiet": False,
    "no_warnings": False,
    "noplaylist": True,
    "cookiefile": carpeta_destino_cookies,
    "ffmpeg_location": ruta_ffmpeg,
    "format": "worstvideo+worstaudio/worst",
    "merge_output_format": "mp4",
    "outtmpl": "%(title)s.%(ext)s",
    "http_headers": {
        "User-Agent": USER_AGENT_CHROME,
        "Referer": "https://www.bilibili.com/",
        "Origin": "https://www.bilibili.com",
    }
}

try:
    with YoutubeDL(opciones) as ydl:
        ydl.download([url])

    print("✅ Prueba de descarga finalizada.")

except Exception as e:
    print("❌ Error de descarga:", e)
