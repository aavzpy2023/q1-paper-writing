# Output: size, format and fonts for production

Read this before saving, and again if the journal rejects the figure files.
Everything here is a production constraint; none of it changes what the
figure claims.

## Contents
1. Physical size first
2. Vector or raster
3. Fonts
4. Raster resolution
5. Naming, deposit and provenance
6. Submission checklist

## 1. Physical size first

Draw the figure at the width it will be printed. The widths are set by the
journal's layout, and the common ones are:

| Target | Width |
|---|---|
| Single column, most two-column journals | 85 mm (3.35 in) |
| 1.5 column, where offered | 114-120 mm |
| Double column / full page width | 174-180 mm (6.9 in) |
| Single-column (one-column layout) journals | 140-170 mm |

Height is a free choice bounded by the page: keep a figure under about
230 mm so it does not need its own page, and prefer the aspect ratio that
fits the data rather than filling the box.

`paper_style.figure(width="single"|"onehalf"|"double", venue=...)` resolves
the width from a venue table and falls back to 85/120/180 mm with a note in
the report. Pass millimetres directly when the journal's guide gives an
exact number: `width=88`.

If the journal states a width, that number wins over anything here. Find it
in the author guidelines, with the date you read them.

## 2. Vector or raster

- **Vector PDF** is the default for submission: resolution-independent, and
  what most publishers' production systems want. EPS only when the journal
  explicitly asks for it.
- **SVG** for a preprint page or a repository README, not for submission.
- **PNG** when a raster file is required, or when the figure contains an
  image, a heatmap of a very large matrix, or a scatter of hundreds of
  thousands of points that would make a vector file slow to open.
- **Never JPEG** for a plot. Its compression puts halos around lines and
  text. JPEG is for photographs only, and converting a JPEG into a PDF does
  not make it vector.
- **TIFF** only where the journal demands it, and then with LZW compression
  and the colour profile it specifies.

Mixed figures - a vector plot over a raster image layer - are legitimate:
rasterize only the heavy layer (`ax.set_rasterized(True)` on that artist,
or `rasterized=True` on the call) and keep the axes, text and lines vector.
Converting the whole figure to raster to make it smaller throws away the
text quality that makes a figure readable.

Keep the vector original even when you submit a raster: a conversion cannot
be undone, and the revision will ask for a change.

## 3. Fonts

- Embed or outline every font. A vector file with unembedded fonts renders
  with substitutes in the publisher's system, which silently changes
  spacing and can drop glyphs. With matplotlib, `pdf.fonttype = 42`
  (TrueType) is what `paper_style.py` sets; type-3 fonts are bitmapped
  outlines that some journals reject outright.
- One sans-serif family through all the figures of a paper, and the same
  across figures and panels. Mixing families across figures looks like what
  it is: figures made at different times.
- Mathematical symbols in a figure match the notation in the text - the same
  symbol for the same quantity, the same case, the same subscript.
- Minimum effective size 7 pt after scaling; see `design.md` §3.

## 4. Raster resolution

When a raster file is unavoidable:

- Line art and plots: 600 dpi at final size, 1200 dpi if the journal asks.
- Combination of plot and photograph: 500-600 dpi.
- Photographs and continuous-tone images: 300 dpi.
- Compute it from the physical size, not from the pixel count: an 85 mm
  figure at 600 dpi is about 2008 px wide. A 2000 px image labelled "high
  resolution" is only high resolution if its physical width is small.
- Store at the highest resolution you have and downscale on demand; you
  cannot recover detail by upscaling.

## 5. Naming, deposit and provenance

- One file per figure, named by its number and nothing else that will go
  stale: `fig03_calibration.pdf`, not `final_v2_fixed.pdf`.
- Supplementary figures keep the journal's prefix: `figS2_...`.
- Every figure sits next to its `.prov.json` and the script that made it,
  all three committed. The replication package ships the scripts, not only
  the images.
- Figures are regenerated from the pipeline before submission, never
  patched: if re-running the script does not reproduce the submitted figure
  byte for byte, something is drawn from a file that no longer exists.

## 6. Submission checklist

- [ ] Drawn at the journal's column width, not scaled afterwards.
- [ ] Vector PDF unless a raster format was required; no JPEG plots.
- [ ] Fonts embedded, type 42 rather than type 3.
- [ ] Smallest text at least 7 pt at final size.
- [ ] Legible in grayscale, and checked under the common colour-vision
      deficiencies.
- [ ] Figure count and any colour charges checked against the author
      guidelines, with the date they were read.
- [ ] Caption below the figure, self-contained, error bars defined, *n*
      stated.
- [ ] Numbers in the figure agree with the text and with the macro file.
- [ ] `.prov.json` present, and the script reruns to the same figure.

Adapted, in this skill's own words, from Claus O. Wilke, *Fundamentals of
Data Visualization* (O'Reilly, 2019), chapter 27, plus production
requirements that are the journals' own; see `../SKILL.md` §Attribution.
