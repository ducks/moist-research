import fs from "node:fs";
import woff from "wawoff2";
import opentype from "opentype.js";
const font = opentype.parse(
  (
    await woff.decompress(
      fs.readFileSync(
        "node_modules/@fontsource/inter/files/inter-latin-900-normal.woff2",
      ),
    )
  ).slice().buffer,
);
// Keep every ribbon continuous, including the extra travel on the animated mark.
const symbol = (color, width = 80) =>
  '<g fill="' +
  color +
  '">' +
  [0, 17, 34]
    .map(
      (y) =>
        '<path transform="translate(0 ' +
        y +
        ')" d="M0 4Q10 -3 20 4' +
        Array.from(
          { length: width / 20 - 1 },
          (_, i) => `T${40 + i * 20} 4`,
        ).join("") +
        `V14Q${width - 10} 21 ${width - 20} 14` +
        Array.from(
          { length: width / 20 - 1 },
          (_, i) => `T${width - 40 - i * 20} 14`,
        ).join("") +
        'Z"/>',
    )
    .join("") +
  "</g>";
function svg(name, box, body) {
  fs.writeFileSync(
    "static/" + name + ".svg",
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' +
      box +
      '">' +
      body +
      "</svg>\n",
  );
}
for (const [name, color] of Object.entries({
  waves: "#1014d8",
  mono: "#10100e",
  reverse: "#fff",
}))
  svg("icons/" + name, "0 0 80 52", symbol(color));
svg("icons/wave-strip", "0 0 200 52", symbol("#1014d8", 200));
svg("favicon", "-4 -18 88 88", symbol("#1014d8"));
const type = font.getPath("Moist Research", 96, 44, 48, {
  letterSpacing: -0.05,
});
svg(
  "icons/lockup",
  "0 0 " + Math.ceil(type.getBoundingBox().x2 + 2) + " 52",
  symbol("#1014d8") + '<path fill="#10100e" d="' + type.toPathData(2) + '"/>',
);
