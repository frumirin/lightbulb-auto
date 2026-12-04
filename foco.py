import sys
import focos

# Uso:
#   python foco.py estado
#   python foco.py on
#   python foco.py off
#   python foco.py brillo 30
#   python foco.py color 255 0 0
#   python foco.py noche
#   python foco.py apagar-todo
# (todos afectan a los dos focos)

accion = sys.argv[1] if len(sys.argv) > 1 else "estado"

if accion == "on":
    focos.encender()
elif accion == "off":
    focos.apagar()
elif accion == "brillo":
    focos.brillo(int(sys.argv[2]))
elif accion == "color":
    focos.color(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
elif accion == "noche":
    focos.preset_noche()
elif accion == "apagar-todo":
    focos.preset_apagar_todo()
else:
    for estado in focos.estado():
        print(estado)
