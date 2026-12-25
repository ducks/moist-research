#!/bin/sh
set -eu
for file in assets/source/*.png; do
  target="static/illustrations/$(basename "$file" .png)"
  for width in 750 1536; do
    out="$target.webp"
    if [ "$width" = 750 ]; then out="$target-small.webp"; fi
    if [ "$file" -nt "$out" ] || [ "$0" -nt "$out" ]; then
      magick "$file" -resize "${width}x$((width*2/3))" -background white -gravity center -extent "${width}x$((width*2/3))" -strip -quality 89 -define webp:use-sharp-yuv=true "$out"
    fi
  done
done
for size in 16 32 180; do
  magick -background none -density 600 static/favicon.svg -resize "${size}x$size" "static/icons/$size.png"
done
