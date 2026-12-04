import colorsys
import threading
import time

import mss
import numpy as np

import focos

# Ajustes (probá distintos valores hasta que se vea como te gusta)
MONITOR = 1              # 1 = primer monitor, 2 = segundo monitor (0 = todos juntos)
FPS = 5                # cuántas veces por segundo se actualiza la luz
SUAVIZADO = 0.5          # 0 = no cambia nunca, 1 = salta directo al color nuevo
SATURACION_EXTRA = 1.3   # realza los colores, el promedio de pantalla suele verse apagado
BRILLO_MINIMO = 0.1      # para que en escenas oscuras la luz no se apague del todo

_hilo = None
_parar = threading.Event()


def _color_promedio(sct, monitor):
    """Captura la pantalla y devuelve el color promedio (r, g, b)."""
    captura = np.array(sct.grab(monitor))   # alto x ancho x 4 canales (B, G, R, A)
    muestra = captura[::25, ::25, :3]        # solo 1 de cada 25 píxeles, para ir rápido
    b, g, r = muestra.reshape(-1, 3).mean(axis=0)
    return r, g, b


def _a_dps(r, g, b):
    """Convierte un color RGB (0-255) al formato que entiende el foco."""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    s = min(1.0, s * SATURACION_EXTRA)
    v = max(BRILLO_MINIMO, v)
    hex_color = f"{int(h * 360):04x}{int(s * 1000):04x}{int(v * 1000):04x}"
    return {"20": True, "21": "colour", "24": hex_color}


def _bucle():
    for f in focos.FOCOS.values():
        f.set_socketPersistent(True)   # mantiene la conexión abierta, es más rápido
    suave = None
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[MONITOR]
            while not _parar.is_set():
                inicio = time.time()
                try:
                    actual = _color_promedio(sct, monitor)
                    if suave is None:
                        suave = actual
                    else:
                        suave = tuple(s + SUAVIZADO * (a - s) for s, a in zip(suave, actual))
                    focos.aplicar(_a_dps(*suave), esperar=False)
                except Exception as error:
                    print("Error en modo pantalla:", error)
                    time.sleep(1)
                espera = 1 / FPS - (time.time() - inicio)
                if espera > 0:
                    time.sleep(espera)
    finally:
        for f in focos.FOCOS.values():
            f.set_socketPersistent(False)


def iniciar():
    global _hilo
    if _hilo is not None and _hilo.is_alive():
        return
    _parar.clear()
    _hilo = threading.Thread(target=_bucle, daemon=True)
    _hilo.start()


def detener():
    _parar.set()
    if _hilo is not None and _hilo.is_alive():
        _hilo.join(timeout=2)


def activo():
    return _hilo is not None and _hilo.is_alive()
