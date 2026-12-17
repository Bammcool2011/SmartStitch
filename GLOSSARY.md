# SmartStitch

A raw-processing tool for webtoons/manhwa/manhua: it stitches a folder of page images into one tall image, slices it into output images of roughly a target height without cutting through artwork, and can hand the results to an external post-processor.

## Language

**Raw**:
A single source page image supplied by the user as input.
_Avoid_: page, scan, chapter image

**Stitch process**:
One full run: every **working directory** under the input folder is loaded, combined, sliced and saved.
_Avoid_: job, batch, render

**Working directory**:
A folder of **raws** treated as one unit, carrying its own input, output and post-process paths.
_Avoid_: chapter folder, work folder, workdir

**Combined image**:
The single tall image produced by stacking all **raws** of a **working directory** vertically.
_Avoid_: stitched image, canvas

**Slice point**:
The row of the **combined image** at which one output image ends and the next begins.
_Avoid_: cut line, split line, boundary

**Detector**:
The component that picks **slice points** — either by scanning pixel rows (pixel comparison) or by cutting at fixed intervals (direct slicing).

**Rough Output Height**:
The target, non-exact height of each output image; a **detector** moves a **slice point** away when the target row would cut through artwork.
_Avoid_: Rough Panel Height, split height, panel height

**Settings profile**:
A named set of saved settings that can be switched as a unit.
_Avoid_: preset, config profile

**Post-process**:
An external program run after saving, on the output files of a **working directory**.
_Avoid_: postprocessing hook, after-step
