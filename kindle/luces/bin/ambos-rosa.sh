#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "ambos-rosa -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/ambos-rosa" >> /mnt/us/luces.log 2>&1
