#!/bin/sh
D=$(dirname "$0"); mkdir -p "$D/../logs"
"$D/etapa-integrar.sh" && "$D/etapa-binary.sh" && echo ISO_PRONTA >> "$D/../logs/binary.log"
