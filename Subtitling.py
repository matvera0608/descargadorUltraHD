from urllib.parse import urlparse, parse_qs
import string, re, threading
from Deno import *
from Cookies import *
from Elementos import *
from yt_dlp_UPDATES import *


def procesar_subtítulos(ventana, url, destino, idioma, ruta_cookie=None, progreso=None, en_segundo_plano=None, cola_de_eventos=None, on_finalizar=None):
    def aviso(texto, color):
        if ventana is None:
            return
        try:
            if ventana.winfo_exists():
                ventana.after(0, lambda: mostrar_aviso(ventana, texto, color))
        except Exception:
            pass
    def ejecutar():
        try:
            descarga_exitosa = descargar_subtítulos(ventana, url, destino, idioma, ruta_cookie)
            if descarga_exitosa:
                aviso("SUBTÍTULO DESCARGADO CORRECTAMENTE", colors["successfully"])
            else:
                aviso("ERROR AL DESCARGAR SUBTÍTULO", colors["error"])
        except Exception as e: #Este Exception sirve para controlar mejor las excepciones en caso de que ocurra un fallo.
            if progreso is not None:
                try:
                    ventana.after(0, lambda: cerrar_seguro(progreso))
                except Exception:
                    pass
            print(f"Error al descargar subtítulos: {e}")

        if cola_de_eventos is not None:
            cola_de_eventos.put(("subtitulos_listos", descarga_exitosa, idioma)) #¿Qué hace el put?

        if on_finalizar is not None and ventana is not None:
            try:
                ventana.after(0, lambda: on_finalizar(descarga_exitosa))
            except Exception:
                pass

        return descarga_exitosa

    if en_segundo_plano:
        hilo = threading.Thread(target=ejecutar, daemon=True)
        hilo.start()
        return hilo
    
    return ejecutar()


def obtener_subtítulos_disponibles(url, archivo_de_cookie=None):
    subt_ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "no_warnings": False,
        "listsubtitles": True,
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Referer": "https://www.bilibili.com/",
        }
    }

    es_de_bilibili = "bilibili.com" in urlparse(url).netloc.lower()

    if es_de_bilibili:
      subt_ydl_opts.pop("cookiefile", None)
      subt_ydl_opts.update(obtener_config_cookies("edge"))
    elif isinstance(archivo_de_cookie, dict) and archivo_de_cookie:
      subt_ydl_opts.update(archivo_de_cookie)
    elif isinstance(archivo_de_cookie, str) and archivo_de_cookie.strip():
      subt_ydl_opts["cookiefile"] = archivo_de_cookie.strip()
    else:
      subt_ydl_opts.update(obtener_config_cookies("edge"))

    print("🧪 Opciones subtítulos:", subt_ydl_opts)
    
    try:
        info = ejecutar_ydl_con_respaldo_cookies(subt_ydl_opts, url, download=False,ruta_cookie_respaldo=carpeta_destino_cookies)
            
        print("========== SUBTÍTULOS ==========")
        print(info.get("subtitles"))
        
        print("========== AUTOMÁTICOS ==========")
        print(info.get("automatic_captions"))
        
        print("========== REQUESTED ==========")
        print(info.get("requested_subtitles"))
        
        print("========== CLAVES INFO ==========")
        print(info.keys())
        
        subs = {}
        
        es_youtube = any(dominio in urlparse(url).netloc.lower() for dominio in ("youtube.com", "youtu.be", "youtube-nocookie.com"))

        if es_youtube:
            
            #Esto hace que conserve los subtítulos disponibles normales
            subs.update(info.get("subtitles") or {})
            
            #Esto hace que muestre los subtítulos automáticos
            automaticos = info.get("automatic_captions") or {}
            
            
            for idioma, pistas in automaticos.items():
                pistas_originales = [
                pista
                for pista in pistas
                if not parse_qs(
                    urlparse(pista.get("url", "")).query).get("tlang")
                ]

                if pistas_originales:
                    subs.setdefault(idioma, pistas_originales)
            
        else:
            
            # Mantener el comportamiento actual para otras plataformas.
            for key in [
                "subtitles",
                "automatic_captions",
                "requested_subtitles"
            ]:
                if info.get(key):
                    subs.update(info[key])
        
        idiomas = [idioma for idioma in subs if idioma != "danmaku"]
        
        
        return idiomas, info
    
    except Exception as e:
        print(f"Error al obtener subtítulos: {e}")
        return [], {}


def descargar_subtítulos(ventana, url, destino, idioma, archivo_de_cookie=None):
    try:
        idiomas, info = obtener_subtítulos_disponibles(url, archivo_de_cookie)
        
        if not idiomas:
            mostrar_aviso(ventana, "No hay subtítulos", colors["error"])
            return False
        
        info_dict = dict(info)
        
        subtítulos = info_dict.get("subtitles") or {}
        subtítulos_automáticos = info_dict.get("automatic_captions") or {}
        datos_del_subtitulo = (subtítulos.get(idioma) or subtítulos_automáticos.get(idioma))

        if datos_del_subtitulo:
            datos = datos_del_subtitulo[0].get("data")

            if datos:
                nombre_video = info_dict.get("title", "subtitulo")
                ruta_srt = os.path.join(destino, f"{nombre_video}.srt")

                with open(ruta_srt, "w", encoding="utf-8") as archivo:
                    archivo.write(datos)

                print(f"✅ Subtítulo guardado en: {ruta_srt}")
                mostrar_aviso(
                    ventana,
                    "Subtítulo guardado",
                    colors["successfully"]
                )
                return True
        
        
        opts = {
                "logger": None,
                "quiet": False,
                "no_warnings": False,
                "skip_download": True,
                "writesubtitles": True,
                "outtmpl": os.path.join(destino, "%(title)s.%(ext)s"),
                "subtitlesformat": "srt",
                "subtitleslangs": [idioma],
                "writeautomaticsub": True,
                "js_runtimes":   {
                    "deno": {
                            "path": RUTA_DENO
                            }
                    },
                "remote_components": ["ejs:github"]
                }
        
        opts.update(obtener_opciones_de_deno())
        
        if "bilibili.com" in urlparse(url).netloc.lower():
          opts.pop("cookiefile", None)
          opts.update(obtener_config_cookies("edge"))
        elif isinstance(archivo_de_cookie, dict) and archivo_de_cookie:
          opts.update(archivo_de_cookie)
        elif isinstance(archivo_de_cookie, str) and archivo_de_cookie.strip():
          opts["cookiefile"] = archivo_de_cookie.strip()
        else:
          opts.update(obtener_config_cookies("edge"))

        ejecutar_ydl_con_respaldo_cookies(opts, url, download=True, ruta_cookie_respaldo=carpeta_destino_cookies)
            
        
        archivo_sub = glob.glob(os.path.join(destino, "*.srt"))
            
        if archivo_sub:
            mostrar_aviso(ventana, f"Subtítulo guardado", colors["successfully"])
            return True
        else:
            mostrar_aviso(ventana, "No se generó archivo de subtítulos", colors["error"])
            return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    

def limpiar_repeticiones(ruta_srt):
    def normalizar_texto(texto):
        return texto.lower().translate(str.maketrans("", "", string.punctuation))
    
    with open(ruta_srt, "r", encoding="utf-8") as archivo:
        contenido = archivo.read().strip()
    
       
    bloques = re.split(r"\n\s*\n", contenido.strip())
    bloques_limpios = []
    tiempo_anterior = ""
    texto_anterior = ""
    repeticiónEliminada = 0
    for bloque in bloques:
        lineas = bloque.splitlines()
        if len(lineas) < 3:
            bloques_limpios.append(bloque)
            continue
        
        tiempo = lineas[1].strip()
        texto = " ".join(lineas[2:]).strip()
        textoNormalizado = normalizar_texto(texto)

        repetición = False
        if texto_anterior:
            # Si más del 70% del texto anterior está incluido en el actual, se considera repetición
            interseccion = len(set(texto_anterior.split()) & set(textoNormalizado.split()))
            proporcion = interseccion / max(len(texto.split()), 1)
            
            #Se creó una variable para tener más control de los segmentos de la oración, esto es para que
            #a la hora de limpiar subtítulos se pueda garantizar que dice con el fin de traducir a otro idioma
            fin_anterior = tiempo_anterior.split(" --> ")[1].strip()
            inicio_actual = tiempo.split(" --> ")[0].strip()

            if proporcion > 0.8 and fin_anterior == inicio_actual:
                repetición = True
        
        if repetición:
            repeticiónEliminada += 1
            print(f"Total de repeticiones eliminadas: {lineas[0]}")
        else:
            bloques_limpios.append(bloque)
            texto_anterior = textoNormalizado
            tiempo_anterior = tiempo
    
    print(f"✔ Limpieza completada. Repeticiones eliminadas: {repeticiónEliminada}")
    
    contenido_final = "\n\n".join(bloques_limpios)
    ruta_limpia = ruta_srt.replace(".srt", "_limpio.srt")
    with open(ruta_limpia, "w", encoding="utf-8") as archivo:
        archivo.write(contenido_final)