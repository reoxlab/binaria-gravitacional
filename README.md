# binaria-gravitacional — Reox Lab

Vídeo corto (45,0 s, 1080×1920, 30 fps): dos estrellas de 1 y 2 masas
solares separadas 1 pársec (3,26 años luz), órbita circular alrededor
del centro de masas común. Se integra con salto de rana en Python
(unidades SI; posiciones en pársecs, velocidades en m/s) y se mide el
periodo contra la tercera ley de Kepler. Contraste: la misma binaria
con masas iguales (1+1) a igual escala y mismo tiempo simulado.

- `modelo.py` — integrador y medición (periodo por cruce de ángulo,
  excentricidad por vector e, deriva de energía).
- `test_modelo.py` — pruebas del modelo.
- `render.py` — fotogramas PIL + ffmpeg; logo v2 en cabecera, pastilla
  «Simulado con Python», tarjeta de suscripción solo al final.
- `resultados.json` — cifras medidas de la corrida.
- Música propia CC0 1.0, variante pulso (hash MD5 del slug módulo 3 = 2;
  orden épica, ambiente, pulso), máster en `~/musica-reoxlab/`.
- Simulado con Python. Ciencia y tecnología sin humo — @reoxlab.
