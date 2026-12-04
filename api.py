from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import focos
import pantalla

app = FastAPI(title="Luces")

# Si el modo pantalla está activo y pedís otra cosa (un preset, un color...),
# lo frenamos para que no pise el cambio.
RUTAS_QUE_CAMBIAN_LUCES = ("/preset", "/encender", "/apagar", "/foco", "/brillo", "/color")


@app.middleware("http")
async def frenar_pantalla_si_cambian_luces(request, call_next):
    if request.url.path.startswith(RUTAS_QUE_CAMBIAN_LUCES):
        pantalla.detener()
    return await call_next(request)

# Nota: las acciones usan GET a propósito, para poder llamarlas desde el
# navegador básico del Kindle (o con un simple curl) sin JavaScript.


@app.get("/estado")
def estado():
    return focos.estado()


@app.get("/encender")
def encender_todos():
    focos.encender()
    return {"ok": True}


@app.get("/apagar")
def apagar_todos():
    focos.apagar()
    return {"ok": True}


@app.get("/foco/{numero}/encender")
def encender_uno(numero: int):
    focos.encender(numero)
    return {"ok": True}


@app.get("/foco/{numero}/apagar")
def apagar_uno(numero: int):
    focos.apagar(numero)
    return {"ok": True}


@app.get("/brillo/{porcentaje}")
def poner_brillo(porcentaje: int):
    focos.brillo(porcentaje)
    return {"ok": True}


@app.get("/color/{r}/{g}/{b}")
def poner_color(r: int, g: int, b: int):
    focos.color(r, g, b)
    return {"ok": True}


@app.get("/preset/encender-todo")
def preset_encender_todo():
    focos.preset_encender_todo()
    return {"ok": True}


@app.get("/preset/noche")
def preset_noche():
    focos.preset_noche()
    return {"ok": True}


@app.get("/preset/apagar-todo")
def preset_apagar_todo():
    focos.preset_apagar_todo()
    return {"ok": True}


@app.get("/preset/{nombre}")
def preset(nombre: str):
    funcion = focos.PRESETS.get(nombre)
    if funcion is None:
        raise HTTPException(status_code=404, detail="Ese preset no existe")
    funcion()
    return {"ok": True}


@app.get("/pantalla/on")
def pantalla_on():
    pantalla.iniciar()
    return {"ok": True}


@app.get("/pantalla/off")
def pantalla_off():
    pantalla.detener()
    return {"ok": True}


# Página simple para el Kindle: botones grandes. Cada link apunta a un
# iframe oculto, así la página no cambia al apretar un botón.
PAGINA = """
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Luces</title>
<style>
  body { font-family: sans-serif; text-align: center; }
  a { display: block; border: 3px solid black; padding: 30px;
      margin: 20px; font-size: 32px; color: black; text-decoration: none; }
</style>
</head>
<body>
  <a href="/preset/apagar-todo" target="oculto">Apagar todo</a>
  <a href="/preset/noche" target="oculto">Luz de noche</a>
  <a href="/preset/encender-todo" target="oculto">Encender todo</a>
  <a href="/preset/escritorio-calido" target="oculto">Escritorio: blanco cálido</a>
  <a href="/preset/rojo-80" target="oculto">Ambos: rojo 80%</a>
  <a href="/preset/escritorio-rosa" target="oculto">Escritorio: rosa</a>
  <a href="/preset/ambos-rosa" target="oculto">Ambos: rosa</a>
  <iframe name="oculto" style="display:none"></iframe>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA
