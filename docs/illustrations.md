# Drawing office

The master PNGs in assets/source/ were generated with OpenAI image generation. These are conceptual drawings. Neither the lamp nor any machine is a manufacturer’s specification. The lamp measurement text is separate in static/illustrations/dimensions.svg. Edit that SVG against the 700 × 467 reference coordinates.

| Figure | Master stem | Subject |
| --- | --- | --- |
| 01 | enlightenment | Articulated desk lamp |
| 02 | zoned | Isometric urban block |
| 03 | showrunner | Television production set |
| 04 | scrapyard | Exploded rack server |
| 05 | high-inference | Botanical classification and neural network |
| 06 | return-on-inference | Mechanical adding machine |
| 07 | nixify | Exploded storage layers |
| 08 | ollo | Autonomous computing apparatus |
| 09 | bloodwork | Blood Pressure pilot timings (authored directly in static/illustrations/bloodwork.svg at 1.4 px/ms) |
| 10 | rattle | One bias edit, a 17 × 17 grid of the 289 input pairs in the Ollo repair (authored directly in static/illustrations/rattle.svg) |
| 11 | anyware | Two routes for the same release, local HTTP and simulated USB (authored directly in static/illustrations/anyware.svg) |
| 12 | noware | Median local delivery through exit for copy and two archives, drawn directly in static/illustrations/noware.svg |
| 13 | manpower | Replies about semantic newlines, grouped by other work in the message (authored directly in static/illustrations/manpower.svg) |
| 14 | bloodsport | Python ports passing all 51 calls by task (authored directly in static/illustrations/bloodsport.svg) |

## Production procedure

1. Produce a landscape 3:2 plate at least 1536 × 1024. Use a white field, blue copperplate contours, cross-hatching, stippled shade, visible fasteners and sparse dimension lines. Limit yellow to one active detail. Avoid generated labels. Keep masters separate from web exports.
2. Save assets/source/SLUG.png. Run make optimize. ImageMagick fits the drawing to 1536 × 1024 and 750 × 500 and writes WebP at quality 89. CSS multiply compositing lets white paper take the page color. Inspect edges against paper at both sizes.
3. Set figure_number, figure_title, figure_asset and figure_alt. The path is relative to static/. Optional fields include annotations, width, height, caption, credit and detail. Use SVG overlays with a matching aspect ratio. For an authored SVG plate specify its native width and height.
4. Run make check and make screenshots. Check the record, the homepage feature and keyboard focus. Each feature loads its own illustration. An unillustrated record leaves the plate empty.

To embed a catalog plate in an article use these two Tera directives on separate lines with empty lines around the block.

```
{% set experiment = "zoned" %}
{% include "shortcodes/plate.html" %}
```
