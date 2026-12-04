#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "apagar -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/apagar-todo" >> /mnt/us/luces.log 2>&1
