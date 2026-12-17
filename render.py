"""Render del vídeo Reox Lab «binaria-gravitacional» (1080x1920, 45,0 s).

Esqueleto maestro §2.3: gancho con promesa (0-3 s), referencia (3-10 s),
medición con reloj simulado (10-20 s), núcleo técnico con fragmento de
código fijo (20-24 s), bucle abierto y contraste 1+2 contra 1+1 a igual
escala y mismo tiempo simulado (24-36 s), veredicto (36-42 s) y tarjeta
de suscripción solo al final (42-45 s). Logo v2 en cabecera, pastilla
«Simulado con Python», español, pársec declarado. Tema musical propio
CC0 variante pulso (hash MD5 del slug módulo 3 = 2; orden épica,
ambiente, pulso), máster en ~/musica-reoxlab/.
"""

import bisect
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from modelo import simular

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21)
VINO = (128, 0, 30)
DORADO = (204, 167, 87)
BLANCO = (245, 240, 230)
GRIS = (190, 185, 175)
FUENTE = os.path.expanduser("~/.fonts/Montserrat-Variable.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
MUSICA = os.path.expanduser(
    "~/musica-reoxlab/reoxlab-tema-pulso-45s-norm.wav")
SALIDA = "binaria-gravitacional-9x16-v100.mp4"


def fuente(tamano, peso=700):
    """Fuente Montserrat del tamaño y peso pedidos.

    Parámetros: tamano (px), peso (100-900). Devuelve la fuente PIL;
    si la variable no acepta el eje, devuelve la de peso por defecto.
    """
    f = ImageFont.truetype(FUENTE, tamano)
    try:
        f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f


def fmt(numero, decimales=1):
    """Formatea un número con coma decimal española.

    Parámetros: numero, decimales. Devuelve el texto, p. ej. «54,1».
    """
    return f"{numero:.{decimales}f}".replace(".", ",")


def fondo_estrellado():
    """Fondo carbón con campo de estrellas tenue y viñeta vino.

    Sin parámetros. Devuelve la imagen base 1080x1920 reutilizable.
    """
    img = Image.new("RGB", (ANCHO, ALTO), CARBON)
    capa = Image.new("RGB", (ANCHO, ALTO), (0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.ellipse([-500, -700, 700, 500], fill=(38, 4, 14))
    d.ellipse([500, 1300, 1600, 2400], fill=(30, 3, 12))
    img = Image.blend(img, Image.blend(img, capa.filter(
        ImageFilter.GaussianBlur(220)), 0.85), 0.9)
    d = ImageDraw.Draw(img)
    rng = random.Random(20261216)
    for _ in range(420):
        x, y = rng.uniform(0, ANCHO), rng.uniform(0, ALTO)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        brillo = rng.randint(45, 150)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(brillo, brillo, int(brillo * 0.92)))
    return img


def logo_redondo(tamano=104):
    """Logo v2 circuito dorado recortado en círculo.

    Parámetro: tamano (px de lado). Devuelve imagen RGBA con alfa.
    """
    logo = Image.open("assets/logo-v2.png").convert("RGB")
    # Recorte central sobre la R para que el símbolo se lea en pequeño.
    lado = logo.width
    logo = logo.crop((int(lado * 0.13), int(lado * 0.08),
                      int(lado * 0.93), int(lado * 0.88)))
    logo = logo.resize((tamano, tamano), Image.LANCZOS)
    mascara = Image.new("L", (tamano, tamano), 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, tamano, tamano], fill=255)
    salida = Image.new("RGBA", (tamano, tamano), (0, 0, 0, 0))
    salida.paste(logo, (0, 0), mascara)
    return salida


_CACHE_RESPLANDOR = {}


def resplandor(color, radio):
    """Sprite de resplandor radial para una estrella.

    Parámetros: color (RGB), radio (px). Devuelve imagen RGBA con alfa
    decreciente desde el centro.
    """
    clave = (color, radio)
    if clave in _CACHE_RESPLANDOR:
        return _CACHE_RESPLANDOR[clave]
    tamano = radio * 2
    sprite = Image.new("RGBA", (tamano, tamano), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)
    for r in range(radio, 0, -2):
        alfa = int(120 * (1 - r / radio) ** 2)
        d.ellipse([radio - r, radio - r, radio + r, radio + r],
                  fill=color + (alfa,))
    sprite = sprite.filter(ImageFilter.GaussianBlur(6))
    _CACHE_RESPLANDOR[clave] = sprite
    return sprite


def texto_centrado(d, y, texto, f, color=BLANCO, x=ANCHO // 2):
    """Dibuja texto centrado en x con sombra suave.

    Parámetros: d (dibujo), y (centro vertical), texto, f (fuente),
    color, x (centro horizontal). No devuelve nada.
    """
    d.text((x + 2, y + 2), texto, font=f, fill=(0, 0, 0), anchor="mm")
    d.text((x, y), texto, font=f, fill=color, anchor="mm")


def cabecera(img):
    """Cabecera fija: logo v2, REOX LAB y pastilla de herramienta.

    Parámetro: img (imagen RGBA). No devuelve nada; dibuja en sitio.
    """
    img.alpha_composite(logo_redondo(), (52, 44))
    d = ImageDraw.Draw(img)
    d.text((176, 72), "REOX LAB", font=fuente(56, 800), fill=DORADO,
           anchor="lm")
    d.text((178, 126), "Ciencia y tecnología sin humo",
           font=fuente(30, 500), fill=GRIS, anchor="lm")
    # Pastilla «Simulado con Python» bajo la cabecera (y 166-218).
    d.rounded_rectangle([52, 166, 430, 218], radius=26,
                        fill=(45, 8, 20, 235), outline=DORADO, width=2)
    texto_centrado(d, 192, "Simulado con Python", fuente(32, 700),
                   DORADO, x=241)


def posicion_en(resultado, t_anios):
    """Posiciones interpoladas de ambas estrellas en un tiempo dado.

    Parámetros: resultado (dict de simular), t_anios. Devuelve la lista
    [(x1, y1), (x2, y2)] en pársecs, interpolada linealmente.
    """
    tiempos = resultado["tiempos"]
    i = bisect.bisect_left(tiempos, t_anios)
    i = max(1, min(i, len(tiempos) - 1))
    t0, t1 = tiempos[i - 1], tiempos[i]
    frac = 0.0 if t1 == t0 else (t_anios - t0) / (t1 - t0)
    salida = []
    for estrella in range(2):
        p0 = resultado["trayectoria"][i - 1][estrella]
        p1 = resultado["trayectoria"][i][estrella]
        salida.append((p0[0] + frac * (p1[0] - p0[0]),
                       p0[1] + frac * (p1[1] - p0[1])))
    return salida


def dibujar_binaria(img, resultado, t_anios, centro, escala,
                    etiquetas=None, linea_separacion=False,
                    marca_inicio=False):
    """Dibuja órbitas guía, estelas, estrellas y centro de masas.

    Parámetros: img (RGBA), resultado, t_anios (tiempo simulado),
    centro (px), escala (px por pársec), etiquetas (textos junto a cada
    estrella o None), linea_separacion (une las estrellas), marca_inicio
    (señala el punto de partida de la estrella ligera). No devuelve nada.
    """
    cx, cy = centro
    masas = [resultado["m1"], resultado["m2"]]
    colores = [(240, 235, 220), DORADO]
    radios = [26, 38] if masas[1] > masas[0] else [32, 32]
    if escala < 400:
        radios = [max(16, int(r * 0.62)) for r in radios]
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    # Órbitas guía completas, tenues.
    for i in range(2):
        r_orbita = escala * resultado["separacion_pc"] * masas[1 - i] / sum(masas)
        d.ellipse([cx - r_orbita, cy - r_orbita, cx + r_orbita, cy + r_orbita],
                  outline=colores[i] + (52,), width=2)
    # Estelas: últimos 0,38 de vuelta, con alfa creciente.
    periodo = resultado["periodo_kepler_anios"]
    t_desde = max(0.0, t_anios - 0.38 * periodo)
    n = 90
    for i in range(2):
        puntos = []
        for s in range(n + 1):
            t = t_desde + (t_anios - t_desde) * s / n
            p = posicion_en(resultado, t)[i]
            puntos.append((cx + p[0] * escala, cy - p[1] * escala))
        for s in range(n):
            alfa = int(30 + 200 * s / n)
            d.line([puntos[s], puntos[s + 1]],
                   fill=colores[i] + (alfa,), width=5 if escala >= 400 else 4)
    pos = posicion_en(resultado, t_anios)
    px = [(cx + p[0] * escala, cy - p[1] * escala) for p in pos]
    if linea_separacion:
        d.line([px[0], px[1]], fill=BLANCO + (170,), width=3)
    if marca_inicio:
        p0 = resultado["trayectoria"][0][0]
        mx, my = cx + p0[0] * escala, cy - p0[1] * escala
        d.ellipse([mx - 14, my - 14, mx + 14, my + 14],
                  outline=DORADO + (255,), width=4)
    # Centro de masas: cruz pequeña.
    d.line([cx - 16, cy, cx + 16, cy], fill=GRIS + (220,), width=3)
    d.line([cx, cy - 16, cx, cy + 16], fill=GRIS + (220,), width=3)
    img.alpha_composite(capa)
    for i in range(2):
        brillo = resplandor(colores[i], radios[i] * 3)
        img.alpha_composite(brillo, (int(px[i][0]) - radios[i] * 3,
                                     int(px[i][1]) - radios[i] * 3))
        d = ImageDraw.Draw(img)
        r = radios[i]
        d.ellipse([px[i][0] - r, px[i][1] - r, px[i][0] + r, px[i][1] + r],
                  fill=colores[i] + (255,))
        d.ellipse([px[i][0] - r * 0.45, px[i][1] - r * 0.45,
                   px[i][0] + r * 0.45, px[i][1] + r * 0.45],
                  fill=(255, 252, 240, 255))
        if etiquetas:
            # Etiqueta hacia fuera del centro de masas para no tapar.
            dx = 1 if px[i][0] >= cx else -1
            texto_centrado(d, px[i][1] - r - 34, etiquetas[i],
                           fuente(36, 700), colores[i],
                           x=px[i][0] + dx * 10)


def interpolar(t, t0, t1, v0, v1):
    """Interpola linealmente entre v0 y v1 según t en [t0, t1].

    Parámetros: t, t0, t1 (segundos de vídeo), v0, v1 (valores).
    Devuelve el valor interpolado, saturado en los extremos.
    """
    frac = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    return v0 + frac * (v1 - v0)


def tiempo_principal(t, periodo):
    """Tiempo simulado del caso 1+2 según el segundo de vídeo.

    Parámetros: t (s de vídeo), periodo (años). Devuelve años simulados:
    la vuelta completa se cierra justo a los 20 s de vídeo.
    """
    tramos = [(0, 0.0), (3, 0.16), (10, 0.40), (20, 1.00),
              (24, 1.10), (26, 1.15), (36, 1.15), (42, 1.30)]
    for (ta, va), (tb, vb) in zip(tramos, tramos[1:]):
        if t <= tb:
            return interpolar(t, ta, tb, va, vb) * periodo
    return tramos[-1][1] * periodo


def barra_progreso(d, y, frac, etiqueta):
    """Barra de progreso de la vuelta con su etiqueta.

    Parámetros: d (dibujo), y (centro), frac (0-1), etiqueta (texto).
    No devuelve nada.
    """
    x0, x1 = 140, 940
    d.rounded_rectangle([x0, y - 14, x1, y + 14], radius=14,
                        fill=(60, 55, 58, 255))
    d.rounded_rectangle([x0, y - 14, x0 + (x1 - x0) * min(frac, 1.0), y + 14],
                        radius=14, fill=DORADO + (255,))
    texto_centrado(d, y + 52, etiqueta, fuente(36, 600), GRIS)


def tarjeta_final(base):
    """Tarjeta de suscripción de cierre (42-45 s), fondo vino.

    Parámetro: base (fondo). Devuelve la imagen RGBA del fotograma.
    """
    # Fondo vino con el campo de estrellas atenuado encima.
    img = Image.blend(Image.new("RGB", (ANCHO, ALTO), VINO), base, 0.22)
    img = img.convert("RGBA")
    img.alpha_composite(logo_redondo(300), (ANCHO // 2 - 150, 470))
    d = ImageDraw.Draw(img)
    texto_centrado(d, 900, "¡Suscríbete!", fuente(96, 800), DORADO)
    texto_centrado(d, 1010, "Ciencia y tecnología sin humo",
                   fuente(48, 600), BLANCO)
    texto_centrado(d, 1120, "@reoxlab", fuente(64, 800), DORADO)
    texto_centrado(d, 1260, "Simulado con Python · Música propia CC0 1.0",
                   fuente(34, 500), (235, 210, 190))
    return img


def fotograma(t, base, principal, contraste):
    """Compone el fotograma del segundo t según el esqueleto maestro.

    Parámetros: t (s), base (fondo), principal y contraste (resultados
    de simular). Devuelve la imagen RGB 1080x1920.
    """
    if t >= 42.0:
        return tarjeta_final(base).convert("RGB")
    img = base.convert("RGBA")
    p = principal["periodo_kepler_anios"]
    p_medido_millones = principal["periodo_medido_anios"] / 1e6
    centro, escala = (540, 1050), 700
    t_sim = tiempo_principal(t, p)

    if t < 26.0 or t >= 36.0:
        dibujar_binaria(
            img, principal, t_sim, centro, escala,
            etiquetas=["1 masa solar", "2 masas solares"] if 3 <= t < 10 else None,
            linea_separacion=3 <= t < 10,
            marca_inicio=10 <= t < 24)
    cabecera(img)
    d = ImageDraw.Draw(img)

    if t < 3.0:  # Gancho con promesa.
        texto_centrado(d, 330, "¿Cuánto tarda una órbita", fuente(66, 800))
        texto_centrado(d, 415, "a 1 pársec?", fuente(66, 800), DORADO)
        texto_centrado(d, 1545, "Al final, el periodo medido en años",
                       fuente(42, 700), DORADO)
    elif t < 10.0:  # Referencia.
        texto_centrado(d, 330, "Dos estrellas, un centro común",
                       fuente(58, 800))
        texto_centrado(d, 415, "Se mueven a solo decenas de m/s",
                       fuente(42, 600), GRIS)
        texto_centrado(d, 1545, "Separación: 1 pársec = 3,26 años luz",
                       fuente(44, 700), DORADO)
    elif t < 20.0:  # Medición con reloj simulado.
        millones = t_sim / 1e6
        texto_centrado(d, 320, "Reloj simulado", fuente(52, 700), GRIS)
        texto_centrado(d, 425, f"{fmt(millones)} millones de años",
                       fuente(72, 800), DORADO)
        barra_progreso(d, 1470, t_sim / p,
                       "Buscando el regreso al punto de partida")
    elif t < 24.0:  # Núcleo técnico: código fijo.
        texto_centrado(d, 330, "Así se integra la gravedad", fuente(58, 800))
        deriva = principal["deriva_energia_relativa"]
        # DejaVu en esta línea: Montserrat no trae el superíndice ⁻.
        texto_centrado(d, 415,
                       "Deriva de energía relativa: 3,4×10⁻¹⁴",
                       ImageFont.truetype(
                           "/usr/share/fonts/truetype/dejavu/"
                           "DejaVuSans-Bold.ttf", 40), GRIS)
        # Panel de código fijo, 3 líneas clave del integrador real.
        d.rounded_rectangle([90, 1320, 990, 1585], radius=24,
                            fill=(24, 10, 16, 242), outline=DORADO, width=3)
        lineas = ["acel = G * masa_j * r / dist**3",
                  "vel += acel * dt",
                  "pos += vel * dt"]
        fmono = ImageFont.truetype(MONO, 40)
        for i, linea in enumerate(lineas):
            d.text((140, 1385 + i * 68), linea, font=fmono,
                   fill=(245, 230, 200, 255), anchor="lm")
    elif t < 26.0:  # Bucle abierto.
        texto_centrado(d, 350, "¿Y si pesaran lo mismo?", fuente(64, 800),
                       DORADO)
        texto_centrado(d, 1545, "Falta el caso que lo cambia",
                       fuente(44, 700))
    elif t < 36.0:  # Contraste a igual escala y mismo tiempo simulado.
        t_contraste = interpolar(t, 26.0, 36.0, 0.0, 33.0e6)
        texto_centrado(d, 320, "Mismo tiempo, dos binarias", fuente(58, 800))
        texto_centrado(d, 400,
                       f"{fmt(t_contraste / 1e6)} millones de años simulados",
                       fuente(42, 600), DORADO)
        dibujar_binaria(img, principal, t_contraste, (540, 745), 360)
        dibujar_binaria(img, contraste, t_contraste, (540, 1285), 360)
        d = ImageDraw.Draw(img)
        vueltas_a = t_contraste / principal["periodo_medido_anios"]
        vueltas_b = t_contraste / contraste["periodo_medido_anios"]
        texto_centrado(d, 470,
                       f"1 + 2 masas solares · {fmt(vueltas_a, 2)} vueltas",
                       fuente(42, 700))
        texto_centrado(d, 1012,
                       f"1 + 1 masas solares · {fmt(vueltas_b, 2)} vueltas",
                       fuente(42, 700), GRIS)
        texto_centrado(d, 1565, "Menos masa total: órbita más lenta",
                       fuente(44, 700), DORADO)
    else:  # Veredicto, una cifra por plano.
        if t < 39.0:
            texto_centrado(d, 330, "Periodo medido", fuente(58, 700), GRIS)
            texto_centrado(d, 440, f"{fmt(p_medido_millones)} millones",
                           fuente(88, 800), DORADO)
            texto_centrado(d, 545, "de años por vuelta", fuente(52, 700))
        else:
            texto_centrado(d, 330, "Kepler predice lo mismo", fuente(58, 800))
            dif = principal["diferencia_relativa"] * 100
            texto_centrado(d, 445, f"Diferencia: {fmt(dif, 6)} %",
                           fuente(72, 800), DORADO)
            exc = principal["excentricidad_max"]
            texto_centrado(d, 1545,
                           "Órbita circular: excentricidad 5×10⁻⁸",
                           ImageFont.truetype(
                               "/usr/share/fonts/truetype/dejavu/"
                               "DejaVuSans-Bold.ttf", 40))
    return img.convert("RGB")


def main():
    """Simula ambos casos, renderiza 1350 fotogramas y muxa el audio.

    Sin parámetros. Escribe el MP4 en SALIDA y devuelve su ruta. La
    música es el máster pulso de 45,0 s; el vídeo se codifica a 30 fps
    exactos para cerrar en 45,0 s.
    """
    principal = simular(1.0, 2.0, vueltas=1.35)
    contraste = simular(1.0, 1.0, vueltas=1.05)
    print("principal:", principal["periodo_medido_anios"],
          principal["excentricidad_max"],
          principal["deriva_energia_relativa"], flush=True)
    print("contraste:", contraste["periodo_medido_anios"], flush=True)
    base = fondo_estrellado()
    comando = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
               "-i", MUSICA, "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-crf", "18", "-preset", "medium", "-c:a", "aac",
               "-b:a", "192k", "-t", str(DURACION), SALIDA]
    proceso = subprocess.Popen(comando, stdin=subprocess.PIPE)
    total = int(DURACION * FPS)
    for n in range(total):
        img = fotograma(n / FPS, base, principal, contraste)
        proceso.stdin.write(img.tobytes())
        if n % 150 == 0:
            print(f"fotograma {n}/{total}", flush=True)
    proceso.stdin.close()
    proceso.wait()
    if proceso.returncode != 0:
        sys.exit("ffmpeg falló")
    print("listo:", SALIDA)
    return SALIDA


if __name__ == "__main__":
    main()
