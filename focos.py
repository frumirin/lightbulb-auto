import tinytuya

# Nombres para cada foco, según el número que le pusiste en el .env
NOMBRES = {1: "escritorio", 2: "techo"}


def cargar_env(ruta=".env"):
    """Lee el archivo .env y devuelve un diccionario CLAVE -> valor."""
    datos = {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                datos[clave.strip()] = valor.strip()
    return datos


def conectar_focos():
    """Crea un objeto por cada foco que haya en el .env (DEVICE_ID_1, DEVICE_ID_2, ...)."""
    cfg = cargar_env()
    version = float(cfg.get("VERSION", "3.5"))
    focos = {}
    n = 1
    while f"DEVICE_ID_{n}" in cfg:
        focos[n] = tinytuya.BulbDevice(
            dev_id=cfg[f"DEVICE_ID_{n}"],
            address=cfg[f"IP_{n}"],
            local_key=cfg[f"LOCAL_KEY_{n}"],
            version=version,
        )
        n += 1
    return focos


FOCOS = conectar_focos()


def _elegir(numero=None):
    """Sin número devuelve todos los focos; con número, solo ese."""
    if numero is None:
        return list(FOCOS.values())
    return [FOCOS[numero]]


def estado(numero=None):
    return [f.status() for f in _elegir(numero)]


def encender(numero=None):
    for f in _elegir(numero):
        f.turn_on()


def apagar(numero=None):
    for f in _elegir(numero):
        f.turn_off()


def brillo(porcentaje, numero=None):
    """porcentaje de 0 a 100."""
    for f in _elegir(numero):
        f.set_brightness_percentage(porcentaje)


def color(r, g, b, numero=None):
    """r, g, b de 0 a 255."""
    for f in _elegir(numero):
        f.set_colour(r, g, b)


# ---------- Presets ----------

def preset_apagar_todo():
    apagar()


def preset_encender_todo():
    """Todos los focos prendidos al brillo máximo."""
    for f in _elegir():
        f.turn_on()
        f.set_brightness_percentage(100)


def preset_noche():
    """Luz tenue y cálida en todos los focos."""
    for f in _elegir():
        # Todo en un solo mensaje, para que no prenda primero al máximo.
        # 20 = encendido, 21 = modo, 22 = brillo (10 a 1000), 23 = temperatura (0 = cálido)
        f.set_multiple_values({"20": True, "21": "white", "22": 50, "23": 0})


# ---------- Más presets ----------
# Foco 1 = escritorio, foco 2 = techo

APAGADO = {"20": False}


def aplicar(dps, numero=None, esperar=True):
    """Manda un conjunto de valores de una sola vez a uno o a todos los focos.
    Con esperar=False no espera la respuesta del foco (más rápido)."""
    for f in _elegir(numero):
        f.set_multiple_values(dps, nowait=not esperar)


def _color(h, s, v):
    """h de 0 a 360 (0 = rojo); s y v en porcentaje de 0 a 100."""
    return {"20": True, "21": "colour", "24": f"{h:04x}{s * 10:04x}{v * 10:04x}"}


def _blanco_calido(brillo):
    """brillo en porcentaje de 0 a 100."""
    return {"20": True, "21": "white", "22": max(10, brillo * 10), "23": 0}


def preset_rojo_80():
    """Ambos en rojo, brillo 80 %."""
    aplicar(_color(0, 100, 80))


def preset_escritorio_calido():
    """Solo el escritorio en blanco cálido al 100 %."""
    aplicar(_blanco_calido(100), numero=1)
    aplicar(APAGADO, numero=2)


def preset_escritorio_rosa():
    """Solo el escritorio en rosa (rojo con saturación 80 %), brillo 100 %."""
    aplicar(_color(0, 80, 100), numero=1)
    aplicar(APAGADO, numero=2)


def preset_ambos_rosa():
    """Ambos en rosa (rojo con saturación 80 %), brillo 100 %."""
    aplicar(_color(0, 80, 100))


# Nombre que se usa en la URL: /preset/<nombre>
PRESETS = {
    "rojo-80": preset_rojo_80,
    "escritorio-calido": preset_escritorio_calido,
    "escritorio-rosa": preset_escritorio_rosa,
    "ambos-rosa": preset_ambos_rosa,
}
