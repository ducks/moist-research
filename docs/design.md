# Identity and layout

The primary specimen is docs/homepage.png. The first edition follows the written design specification. No approved screenshot was present in the checkout.

Paper #FAF6EB, ink #10100E and blue #1014D8 form the page. Reserve yellow #FFE86B for details and pale #FFF3AA for row emphasis. Dark mode is the default with #10131B stock, #FAF6EB text, #8FACFF links and #2939EA solid ink. The masthead toggle remembers an explicit choice. Print uses the paper palette. The night-ink filter separates paper, engraving and yellow light before screen blending. CSS tokens live at the top of static/main.css.

The page measures 95% of the screen up to 1710 px. The 51/49 hero uses Inter 900 at 10.4 viewport units up to the composition cap, with 0.88 leading and −0.036 em tracking. The question mark carries the blue ink. IBM Plex Mono sets catalog numbers, dimensions and captions. The mobile breakpoint at 700 px keeps all four navigation links visible and stacks the plate after the supporting text.

## Marks

The masthead and footer use one continuous wave-strip.svg mask with a full wavelength of overscan on each side to avoid tile seams. On hover or keyboard focus it travels by one wavelength inside a fixed frame. Reduced motion keeps the mark stationary.

Use static/icons/lockup.svg for a portable full-color signature with outlined type. The website uses live type beside waves.svg. Use mono.svg for single-ink reproduction and reverse.svg on dark ink. The waves occupy an 80 × 52 box. Keep at least one wave of clear space. Preserve the aspect ratio. The standalone square favicon has additional vertical space. PNG exports are 16, 32 and 180 pixels.

Run npm ci and node scripts/logo.mjs to regenerate paths from the pinned Inter Black font and the wave geometry. Then run make optimize. Fontsource supplied the Latin WOFF2 files. The font license notices travel with the site.

## Verification

Compare screenshots at 1440, 1280 and 375 px. Check the gap between the last letter and the drawing, the question mark, the black rule, the complete answer column and the caption baseline. The homepage pairs one featured experiment with its own plate. The research index uses two columns of illustrated cards and stacks them at 700 px. Each card links to the full record. Search includes the question and finding even though the card shows only the summary.
