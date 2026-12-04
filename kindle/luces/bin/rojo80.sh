#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "rojo-80 -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/rojo-80" >> /mnt/us/luces.log 2>&1
