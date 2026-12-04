#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "escritorio-rosa -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/escritorio-rosa" >> /mnt/us/luces.log 2>&1
