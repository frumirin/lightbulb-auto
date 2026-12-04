#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "escritorio-calido -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/escritorio-calido" >> /mnt/us/luces.log 2>&1
