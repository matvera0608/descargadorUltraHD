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

url = "https://upos-hz-mirrorakam.akamaized.net/upgcxcode/12/70/41976857012/41976857012-1-30064.m4s?e=ig8euxZM2rNcNbdlhoNvNC8BqJIzNbfqXBvEqxTEto8BTrNvN0GvT90W5JZMkX_YN0MvXg8gNEV4NC8xNEV4N03eN0B5tZlqNxTEto8BTrNvNeZVuJ10Kj_g2UB02J0mN0B5tZlqNCNEto8BTrNvNC7MTX502C8f2jmMQJ6mqF2fka1mqx6gqj0eN0B599M=&os=akam&og=cos&trid=9b19d9e4afb74e99bac54415d875863u&nbs=1&uipk=5&oi=3189735239&deadline=1796666116&platform=pc&mid=473823374&gen=playurlv3&upsig=477c900dd2f9ce6d61dd824445bf02c2&uparams=e,os,og,trid,nbs,uipk,oi,deadline,platform,mid,gen&hdnts=exp=1796666116~hmac=34c4eaf89fcbe64fbc5b219a08c572d6f6c23ba821b1ef1e066b7d4b9225abd6&bvc=vod&nettype=0&bw=427733&lrs=0&V=v3.1.4.0&agrr=0&buvid=60E98897-5E4A-2E8A-AC2F-7CE92925BC4E42992infoc&build=0&dl=0&f=u_0_0&qn_dyeid=d03aaf121a338d6200848b076b16d6e4&orderid=0,2"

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
