import os, shutil, glob
from yt_dlp import YoutubeDL

carpeta_de_cookies = os.path.join(os.path.expanduser("~"), "Downloads")
carpeta_destino_cookies = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "yt-dlp", "cookies.txt")

def procesar_cookies():
    carpeta_de_destino = os.path.dirname(carpeta_destino_cookies)
    
    if not os.path.exists(carpeta_de_destino):
        os.makedirs(os.path.dirname(carpeta_destino_cookies), exist_ok=True)
        print("📦 Carpeta de cookies creada en:", os.path.dirname(carpeta_destino_cookies))

    # ==========================================================
    # 1. REUTILIZAR COOKIE YA EXISTENTE
    # ==========================================================
    
    if os.path.isfile(carpeta_destino_cookies):
        print(f"🍪 Reutilizando cookie existente: {carpeta_destino_cookies}")
        return carpeta_destino_cookies
    
    # ==========================================================
    # 2. BUSCAR UNA NUEVA COOKIE EN DOWNLOADS
    # ==========================================================
    
    archivos_de_cookies = glob.glob(os.path.join(carpeta_de_cookies, "*.txt"))
    if not archivos_de_cookies:
        print("No se encontraron archivos de cookies en la carpeta de descargas.")
        return False
    
    print(f"Archivos de cookies encontrados: {archivos_de_cookies}")
    
    mejor_archivo = None
    mejor_puntaje = -1

    for archivo in archivos_de_cookies: #Este for busca el mejor archivo de cookies basado en ciertos criterios
        nombre_archivo = os.path.basename(archivo).lower()
        
        if not nombre_archivo:
            return
        try:
            with open(archivo, "r", encoding="utf-8", errors="ignore") as f: #El with abre el archivo de cookies
                contenido = f.read()
        except Exception:
            continue #Si no se puede leer el archivo, se salta al siguiente

        puntaje = 0

        if "SESSDATA" in contenido:
            puntaje += 100

        puntaje += os.path.getsize(archivo)

        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_archivo = archivo

    
    if not mejor_archivo:
        print("⚠ No se encontró ninguna cookie válida.")
        return False
    
    print(f"✅ Mejor cookie seleccionada:" 
        f"{os.path.basename(mejor_archivo)}")
        
    # ==========================================================
    # 3. MOVER LA NUEVA COOKIE AL DESTINO
    # ==========================================================

    try:
        if os.path.exists(carpeta_destino_cookies):
            os.remove(carpeta_destino_cookies)

        shutil.move(mejor_archivo, carpeta_destino_cookies)
        print(f"📦 Cookie movida a: {carpeta_destino_cookies}")
        print("🎉 Listo para usar BiliBili con login.")
        return carpeta_destino_cookies
    except Exception as e:
        print(f"Error al procesar la cookie: {e}")
        return False


NAVEGADOR_COOKIES = "edge"  # o "firefox"


def obtener_config_cookies(navegador=NAVEGADOR_COOKIES, perfil=None):
    navegador_limpio = (navegador or "").strip().lower()
    if not navegador_limpio:
        return {}

    perfil_limpio = (perfil or "").strip()
    if perfil_limpio:
        return {"cookiesfrombrowser": (navegador_limpio, perfil_limpio)}

    return {"cookiesfrombrowser": (navegador_limpio,)}


def detectar_error_de_cookies(error):
  mensaje = str(error).lower()
  errores = (
      "could not copy",
      "cookie database",
      "failed to decrypt",
      "dpapi",
      "cookiesfrombrowser",
  )
  return any(mensaje_error in mensaje for mensaje_error in errores)




def ejecutar_ydl_con_respaldo_cookies(opts_base, url, download=True, ruta_cookie_respaldo=None):
    opts_intento = opts_base.copy()

    try:
        with YoutubeDL(opts_intento) as ydl:  # type: ignore
            return ydl.extract_info(url, download=download)

    except Exception as e:
        if not detectar_error_de_cookies(e) or "cookiesfrombrowser" not in opts_intento:
            raise

        error_original = e

    print(
        "⚠️ Falló extracción desde navegador, probando respaldo de cookies..."
    )

    opts_respaldo = opts_base.copy()
    opts_respaldo.pop("cookiesfrombrowser", None)

    if (
        not ruta_cookie_respaldo
        or not os.path.isfile(ruta_cookie_respaldo)
        or os.path.getsize(ruta_cookie_respaldo) == 0
    ):
        print("⚠️ No existe un archivo de cookies de respaldo disponible.")
        raise error_original

    opts_respaldo["cookiefile"] = ruta_cookie_respaldo

    print("========== RESPALDO DE COOKIES ==========")
    print("Archivo:", ruta_cookie_respaldo)
    print("Existe:", os.path.isfile(ruta_cookie_respaldo))
    print("Tamaño:", os.path.getsize(ruta_cookie_respaldo))
    print("Cookiefile configurado:", "cookiefile" in opts_respaldo)
    print("=========================================")

    with YoutubeDL(opts_respaldo) as ydl:  # type: ignore
        return ydl.extract_info(url, download=download)
