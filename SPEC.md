# SPEC — binaria-gravitacional (vídeo corto Reox Lab)

- **Publicación:** miércoles 26 de mayo de 2027, 19:00 CST, 5 redes
  (Facebook en la Página «Reox Lab», Instagram, Threads, YouTube, X) +
  TikTok en tanda posterior. Aprobado por Francisco el 2026-12-15.
- **Fuente interna:** reel itss_rodrigo Dg_l-3IoAmR (simulador
  gravitacional C++/Python, binaria 1 y 2 masas solares a 1 pársec).
  Sin leyenda de crédito en vídeo ni textos.

## Concepto

Dos estrellas, 1 y 2 masas solares, separadas 1 pársec: ¿cuánto tarda
una órbita? Se simula el sistema binario y se mide el periodo contra la
tercera ley de Kepler, con la escala de tiempo en pantalla.

## Simulación (Python en Magi)

- Integración N-cuerpos de dos masas con conservación de energía
  verificada; condiciones iniciales declaradas (separación, velocidades).
- Cifras medidas: periodo orbital simulado contra Kepler, excentricidad
  resultante, deriva de energía. Nada copiado del reel.
- Estrellas y estelas llenando el 9:16, reloj de años simulados.

## Formato (esqueleto maestro §2.3)

- 45,0 s, 1080×1920, 30 fps, español, unidades SI (pársec como
  referencia astronómica declarada). Logo v2 en cabecera; pastilla
  «Simulado con Python». Tema musical propio CC0 por slug.
- Gancho con promesa, bucle abierto al entrar al contraste (misma
  binaria con otra separación o masas iguales), fragmento de código
  fijo 1–6 líneas a mitad.
- Una cifra por plano; tarjeta de suscripción solo al final.
- Toda función comentada en español.

## Repos y verificación

- Gitea privado fpena/binaria-gravitacional + GitHub público
  reoxlab/binaria-gravitacional, rama dev.
- Verificación completa antes de programar; FB/YT/X se programan 28
  días antes (22 abr 2027 19:00/19:15), FB siempre Página «Reox Lab»,
  YT @reoxlab, X ≤280 caracteres.
