# lightbulb-auto

Local control of Ledvance SMART+ WiFi bulbs from a PC, with no cloud and no vendor app. It includes a small REST API, a Kindle menu for one-tap presets, and a mode that makes the lights follow the colors on your screen.

A personal project, built because the Ledvance app only works from a phone and offers no way to script anything.

## Features

- **Local control** over the LAN with [`tinytuya`](https://github.com/jasonacox/tinytuya). No cloud round trip.
- **REST API** (FastAPI) for on/off, brightness, color and named presets.
- **Presets** such as night light (dim warm white), desk lamp only, pink, and everything off.
- **Kindle menu** (KUAL extension) to trigger presets from a jailbroken Kindle.
- **Screen mode**: samples your monitor several times per second and sets the bulbs to its average color.
- **Windows autostart** scripts so the API runs in the background.

## How it works

Ledvance SMART+ WiFi bulbs are built on the Tuya platform, but Ledvance restricts access to Tuya's open developer platform, so the usual route for getting a device's local key does not work. The Ledvance app itself shows each bulb's device ID and local key, and with those the bulbs can be controlled directly over the local network (they speak Tuya protocol 3.5 on the LAN).

```
 Browser / phone ─┐
                  ├─▶  FastAPI (PC)  ──LAN──▶  Bulb 1 (desk)
 Kindle (KUAL) ───┘         │           ──LAN──▶  Bulb 2 (ceiling)
                            ▲
                 screen capture (optional)
```

## Requirements

- Python 3.9+
- One or more Ledvance SMART+ WiFi bulbs on the same 2.4 GHz network as the PC
- Optional: a jailbroken Kindle with KUAL

## Setup

1. **Get each bulb's credentials.** In the Ledvance SMART+ app, open the voice assistants section and choose Home Assistant → WiFi → pick the device. It shows the virtual ID (the device ID), the MAC and the local key.
2. **Find each bulb's IP** (router device list, or `python -m tinytuya scan`).
3. **Create a `.env` file** in the project root, without quotes, one block per bulb:

   ```
   VERSION=3.5
   DEVICE_ID_1=your_device_id
   IP_1=192.168.1.x
   LOCAL_KEY_1=your_local_key
   DEVICE_ID_2=your_device_id
   IP_2=192.168.1.y
   LOCAL_KEY_2=your_local_key
   ```

   The bulb numbers match the names in `NOMBRES` in `focos.py` (1 = desk, 2 = ceiling). Edit that dictionary to match your setup. `.env` is git-ignored: never commit it, and never share the keys.
4. **Install dependencies:**

   ```
   python -m pip install -r requirements.txt
   ```

## Run

```
python -m uvicorn api:app --host 0.0.0.0 --port 8010
```

Interactive docs are at `http://localhost:8010/docs`. The first time, Windows asks about the firewall: allow private networks, otherwise other devices cannot reach the API.

There is also a simple command-line version:

```
python foco.py on
python foco.py off
python foco.py brillo 30
python foco.py color 255 0 0
python foco.py noche
```

## API

Actions use `GET` on purpose, so they work from a basic browser and from a plain `wget`.

| Route | What it does |
|---|---|
| `/estado` | Current state of each bulb |
| `/encender`, `/apagar` | All bulbs on / off |
| `/foco/{n}/encender`, `/foco/{n}/apagar` | One bulb on / off |
| `/brillo/{0-100}` | Brightness for all bulbs |
| `/color/{r}/{g}/{b}` | Color for all bulbs |
| `/preset/noche` | Dim warm light |
| `/preset/apagar-todo` | Everything off |
| `/preset/encender-todo` | Everything on, full brightness |
| `/preset/{name}` | Any preset in `PRESETS` (`focos.py`) |
| `/pantalla/on`, `/pantalla/off` | Start / stop screen mode |
| `/` | A page with large buttons for the main presets |

To add a preset, write a function in `focos.py` and register it in the `PRESETS` dictionary.

## Screen mode

`pantalla.py` captures the monitor with `mss`, averages a sample of its pixels, smooths the result and sends it to the bulbs a few times per second. Tunable values at the top of the file: `MONITOR`, `FPS`, `SUAVIZADO`, `SATURACION_EXTRA`, `BRILLO_MINIMO`. Requesting any preset or color while it runs stops it. Protected video (some streaming apps) may be captured as black.

## Kindle (KUAL)

Copy `kindle/luces` into the Kindle's `extensions` folder, after editing `kindle/luces/bin/config.sh` with your PC's local IP and the API port. Each menu entry is a small script that calls the API with `wget`. Menu names must be plain ASCII; accents and symbols made KUAL freeze. The PC must be on and the Kindle on the same network.

## Run on Windows startup

`iniciar-oculto.vbs` starts the API without a visible window (through `iniciar-luces.bat`, which also writes `luces-api.log`). Put a shortcut to it in the folder opened by `Win + R` → `shell:startup`.

## Project structure

```
api.py             FastAPI app and the small web page
focos.py           bulb connections, basic actions, presets
foco.py            command-line interface
pantalla.py        screen-following mode
kindle/luces/      KUAL extension
iniciar-*.bat/vbs  Windows autostart
CLAUDE.md          notes for working on the project with Claude
```

## Security notes

- The API has no authentication and listens on the whole local network. Do not expose it to the internet.
- Treat each bulb's local key like a password.

## Credits

Built on [tinytuya](https://github.com/jasonacox/tinytuya) by Jason Cox.
