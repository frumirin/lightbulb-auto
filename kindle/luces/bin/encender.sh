#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "encender -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/encender-todo" >> /mnt/us/luces.log 2>&1
