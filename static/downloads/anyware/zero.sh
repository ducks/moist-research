set -eu
z=/zero/0install
if [ "$1" = select ]; then
  for p in app data; do
    test -f "$p.tar" || continue
    id=$("$z" digest --algorithm=sha256new "$p.tar")
    echo "$id" > "$p.id"
    "$z" store add "$id" "$p.tar"
    {
      echo '<interface xmlns="http://zero-install.sourceforge.net/2004/injector/interface">'
      echo "<name>$p</name><summary>local fixture</summary>"
      echo "<implementation id=\"$id\" version=\"1\" released=\"2026-12-27\">"
      echo "<manifest-digest sha256new=\"${id#sha256new_}\"/>"
      if [ "$p" = app ]; then
        echo '<command name="run" path="run"/>'
        if [ -f data.tar ]; then
          echo '<requires interface="./data.xml"><environment name="RESOURCE" insert="value" mode="replace"/></requires>'
        fi
      fi
      echo '</implementation></interface>'
    } > "$p.xml"
  done
  "$z" select --offline --xml ./app.xml > plan.xml
else
  for p in app data; do
    test -f "$p.id" || continue
    "$z" store add "$(cat "$p.id")" "$p.tar"
  done
  "$z" run --offline ./plan.xml
fi
