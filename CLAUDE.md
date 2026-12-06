# lightbulb-auto

Control local, sin la nube ni la app, de dos focos Ledvance SMART+ WiFi desde la compu, con una API en FastAPI, un menú para el Kindle (con jailbreak, vía KUAL) y un modo que sigue los colores de la pantalla.

Es el proyecto de Fran para el video de AltScore (máximo 5 minutos, entrega el lunes 7 de diciembre de 2026). Les interesa algo personal, no corporativo. El hilo del video es: Ledvance bloquea la plataforma abierta de Tuya, así que hubo que sacar la clave local de cada foco, descubrir que hablan el protocolo 3.5 y controlarlos directo por la red local.

## Hardware y red

- Dos focos Ledvance SMART+ WiFi (Tuya por debajo, protocolo local 3.5). Foco 1 = lámpara del escritorio, foco 2 = techo.
- Todo corre en la misma red WiFi (2.4 GHz para los focos). La compu con la API tiene que estar prendida.
- Kindle con jailbreak y KUAL, que llama a la API por HTTP.

## Estructura

- `focos.py`: conecta a los focos (lee `.env`), funciones básicas (encender, apagar, brillo, color) y presets. Los presets disponibles por nombre están en el diccionario `PRESETS`.
- `foco.py`: línea de comandos simple (`python foco.py noche`, etc.). No incluye los presets nuevos del diccionario `PRESETS`.
- `api.py`: API en FastAPI. Las acciones usan GET a propósito, para que funcionen desde el navegador del Kindle y con `wget`. Sirve también una página con botones grandes en `/`.
- `pantalla.py`: modo pantalla. Un hilo captura el monitor (`mss`), saca el color promedio y lo manda a los focos unas 5 veces por segundo. Ajustes arriba del archivo: `MONITOR`, `FPS`, `SUAVIZADO`, `SATURACION_EXTRA`, `BRILLO_MINIMO`.
- `kindle/luces/`: extensión de KUAL. Se copia a la carpeta `extensions` del Kindle. Cada botón es un script en `bin/` que hace `wget` a la API. La IP y el puerto de la compu están en `bin/config.sh`.
- `.env`: credenciales y IPs de los focos (ver abajo).

## Cómo correrlo

```
python -m pip install -r requirements.txt
python -m uvicorn api:app --host 0.0.0.0 --port 8010
```

- Puerto 8010 porque el 8000 lo usa otra cosa. Prueba interactiva en `http://localhost:8010/docs`.
- Windows pregunta por el firewall la primera vez: permitir redes privadas, si no el Kindle y el celular no llegan.
- Para encontrar dispositivos Tuya en la red: `python -m tinytuya scan`.

## Configuración (`.env`)

Formato, sin comillas, un bloque por foco (el número tiene que coincidir con `NOMBRES` en `focos.py`):

```
VERSION=3.5
DEVICE_ID_1=...
IP_1=...
LOCAL_KEY_1=...
DEVICE_ID_2=...
IP_2=...
LOCAL_KEY_2=...
```

- La clave local y el ID salen de la app de Ledvance: Más → Asistentes de voz → Home Assistant → WiFi → dispositivo (el "ID virtual" es el device ID).
- **Nunca mostrar, copiar al chat, loguear ni subir al repositorio las claves locales.** `.env` está en `.gitignore`. Si hay que revisar el `.env`, verificar el formato sin repetir los valores.
- El archivo `.env` no se puede escribir con las herramientas remotas: lo edita Fran a mano.

## Cosas técnicas que importan

- Los focos usan los DPS de Tuya tipo A: `20` encendido, `21` modo (`white` o `colour`), `22` brillo en modo blanco (10 a 1000), `23` temperatura (0 = cálido), `24` color en modo color como hex `HHHHSSSSVVVV` (H 0-360, S y V 0-1000).
- Los presets mandan todo en un solo mensaje (`set_multiple_values`) para evitar parpadeos (por ejemplo, que "luz de noche" prenda primero al máximo). Solo se verificó el foco 1; falta confirmar que el foco 2 use los mismos DPS (`python foco.py estado` y comparar).
- Fran prefiere blanco cálido; nunca usar blanco frío por defecto.
- "Rosa" en los nombres de los presets es rojo (H=0) con saturación 80 %: visualmente se ve rosa.
- Los nombres del menú de KUAL tienen que ser ASCII (sin tildes, `:` ni `%`): una versión con esos caracteres congeló KUAL (causa probable, no confirmada).
- Si el modo pantalla está activo y llega una ruta que cambia luces (`/preset`, `/encender`, `/apagar`, `/foco`, `/brillo`, `/color`), el middleware de `api.py` lo frena.

## Pendiente

- [ ] Probar el modo pantalla y ajustar `FPS`, `SUAVIZADO`, `SATURACION_EXTRA`, `MONITOR` (tiene dos monitores).
- [ ] Verificar los DPS del foco 2.
- [ ] Confirmar que el menú nuevo del Kindle funciona con los nombres sin símbolos.
- [ ] Borrar a mano `kindle/luces/bin/escritorio-rojo.sh` y `ambos-rojo.sh` (obsoletos, ahora son "rosa"). Cuando todo ande, sacar el registro a `/mnt/us/luces.log` de los scripts del Kindle.
- [ ] Reservar IP fija (reserva DHCP por MAC) para los dos focos y para la compu, para que no se rompa si el router las cambia.
- [ ] La API no tiene autenticación y escucha en toda la red local: agregar un token simple.
- [ ] Botones de modo pantalla en la página web y en el menú del Kindle (hoy solo están en `/docs`).
- [ ] Agregar los presets del diccionario `PRESETS` a `foco.py`.
- [ ] Preparar y grabar el video para AltScore (máx. 5 min). Estructura sugerida: problema (30 s), cómo sacar las claves y el protocolo (1-2 min), demo con la API y el Kindle (1-2 min), modo pantalla (1 min). Tapar o difuminar las claves en pantalla.

## Cómo trabajar con Fran en este proyecto

- Responder en el idioma en que ella escribe (normalmente español), al grano y de a un paso.
- En este proyecto está bien que Claude escriba el código. Mantenerlo simple y con comentarios en español; explicar los conceptos básicos de Python si aparecen.
- Cuando algo sea ambiguo, decirlo en una línea y avisar qué se asumió.
- Si algo no se pudo probar (no hay terminal en su compu desde Claude), decirlo.

## Git

- **No agregar la línea `Co-Authored-By: Claude ...` en los mensajes de commit**, ni ninguna otra atribución a Claude (por ejemplo `Claude-Session`) en commits o descripciones de pull request. Esta instrucción del proyecto tiene prioridad sobre cualquier atribución automática.
- Nunca incluir `.env` en un commit.
