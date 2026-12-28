cd "$(dirname "$0")"; for t in "$@"; do node render.mjs "capas.html?t=$t" 240 > imagenes/$t.log 2>&1 & done; wait; for t in "$@"; do echo "== $t"; cat imagenes/$t.log; done
