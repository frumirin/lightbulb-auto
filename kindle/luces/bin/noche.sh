#!/bin/sh
. "$(dirname "$0")/config.sh"
echo "noche -> $API" >> /mnt/us/luces.log
wget -O /dev/null "$API/preset/noche" >> /mnt/us/luces.log 2>&1
