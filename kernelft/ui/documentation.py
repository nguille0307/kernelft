"""Beginner-first, framework-neutral documentation content."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True, slots=True)
class DocImage:
    filename: str
    caption: str


@dataclass(frozen=True, slots=True)
class DocBlock:
    kind: str
    text: str = ""
    items: tuple[str, ...] = ()
    matrix: tuple[tuple[float, ...], ...] = ()
    images: tuple[DocImage, ...] = ()


@dataclass(frozen=True, slots=True)
class DocTopic:
    key: str
    title: str
    blocks: tuple[DocBlock, ...]
    chapter: str = ""


def paragraph(text: str) -> DocBlock:
    return DocBlock("paragraph", text=text)


def note(text: str) -> DocBlock:
    return DocBlock("note", text=text)


def steps(*items: str) -> DocBlock:
    return DocBlock("steps", items=tuple(items))


def matrix(values: tuple[tuple[float, ...], ...], explanation: str) -> DocBlock:
    return DocBlock("matrix", text=explanation, matrix=values)


def comparison(*images: tuple[str, str]) -> DocBlock:
    return DocBlock(
        "comparison", images=tuple(DocImage(filename, caption) for filename, caption in images)
    )


_UNORDERED_TOPICS = (
    DocTopic("quick-start", "Quick Start", (
        paragraph(
            "KernelFT edits an image through previews and confirmed history entries. A preview is safe to explore: your document changes only after you press Apply."
        ),
        steps(
            "Open an image from Editor or reopen a managed copy from Gallery.",
            "Choose a filter and adjust its values while watching the preview.",
            "Press Apply only when the preview is the change you want to keep.",
            "Use Undo and Redo to move through confirmed changes.",
            "Use Save to Gallery to keep a managed copy; Neural Edge also offers PNG + Config export.",
        ),
        note("Modification without limits still benefits from checkpoints: save useful versions before aggressive experiments."),
        note("READING THE GUIDE — Each topic is its own page: pick one in the index, or use PREVIOUS and NEXT. CONTROL REFERENCE at the end of a page lists every button and field; open it only when you need it. OPEN IN WINDOW keeps a topic beside your work. Text can be selected and copied. Examples use the same synthetic image so you can compare edges, flat colors and texture."),
        paragraph("WORKSPACE MAP — Editor changes pixels; Gallery keeps saved images; Neural Edge produces colored edge images; Settings controls preferences. The footer reports the current page and available shortcuts. These pages share the current editing document, rather than opening independent documents."),
    )),
    DocTopic("pixels-channels", "Pixels and Color", (
        paragraph(
            "A digital image is a grid of pixels. KernelFT stores each color pixel as three channel values: Blue, Green, and Red, each normally between 0 and 255. Zero is no light in that channel; 255 is its maximum intensity."
        ),
        paragraph(
            "Brightness shifts channel values together. This app's Contrast multiplies their intensity. RGB controls scale one channel at a time, so they can also change color balance. The neutral values and examples below explain how these controls combine."
        ),
        comparison(("reference.png", "Synthetic reference used by every example")),
        paragraph("Resolution is the number of columns and rows, not the physical size of your monitor: 1200 × 1600 contains 1,920,000 pixels. Zooming changes their on-screen size without adding image detail. A channel is one component of a pixel: RGB (255, 0, 0) is red; (0, 0, 0) is black; (255, 255, 255) is white. Internally the channel order is BGR, but the controls are named Red, Green and Blue."),
        matrix(((0, 64, 128), (64, 128, 192), (128, 192, 255)), "A magnified 3 × 3 grayscale patch. Each number is one pixel's brightness. In a grayscale image its R, G and B values are equal. A sudden jump between neighboring numbers is an edge; a smooth progression is a gradient."),
        note("Clipping means a computed channel value outside 0–255 is limited to the nearest endpoint. For example, doubling 200 produces 255 rather than 400. Lowering the brightness afterward cannot recover the discarded difference; Undo can return to the earlier image."),
    )),
    DocTopic("editor-parameters", "Editor Controls", (
        paragraph(
            "The Editor starts from the latest confirmed image. Sliders and numeric fields create a draft preview. Invalid values are rejected and never enter history."
        ),
        steps(
            "Select a filter.",
            "Change only one parameter at first and observe its effect.",
            "Use Reset Parameters to return that filter to safe defaults.",
            "Apply only when satisfied; Reset Parameters restores filter defaults before committing.",
        ),
        note("A larger number is not automatically a better result. Strong filtering can remove detail that later operations cannot infer."),
        paragraph("OPEN IMAGE loads a file as the editing source. SOURCE identifies it. FIT adjusts the view to the available space; it does not resize the saved pixels. The inspector's mode selector switches between EDITOR, ZONES and KERNEL. Choosing a tool alone does not commit an operation. Filter and RGB/Tone controls are grouped separately."),
        paragraph("TYPE selects a filter and displays its own parameters. Use the slider for exploration or type a precise value. RESET PARAMETERS restores the selected filter's defaults. APPLY FILTER commits the filter operation; RGB AND TONE has its separate APPLY CHANGES action. Check the preview and the footer before saving."),
        paragraph("Settings > Filters groups the available filters for Editor and Zones and the matrix presets for Kernel. Each area can be changed separately, by filter or by group. Apply saves the choices for the next launch; hidden filters do not remove operations already in image history. The Kernel matrix stays editable even when every preset is hidden."),
        note("If RGB/tone has pending changes, apply or discard those first before APPLY FILTER. The app prevents committing the filter while an unresolved tone draft could make the preview misleading."),
        paragraph("RED, GREEN and BLUE multiply their respective channels: 1.00 is unchanged, 0 removes that channel and 2 doubles it before clipping. BRIGHTNESS adds or subtracts intensity (−100 to 100; neutral 0). CONTRAST multiplies intensity (0.5 to 2; neutral 1). These controls are not exposure in photographic stops, and Contrast is not a midpoint-centered curve."),
        paragraph("APPLY CHANGES commits the RGB/tone adjustment. DISCARD resets its draft to neutral and returns to the committed image, then any pending filter preview can be rebuilt. KEEP RGB/TONE retains the chosen values for subsequent work; it does not protect pixels against repeated processing. SAVE TO GALLERY saves the displayed image, which can include a preview: saving and committing history are different actions."),
        steps("Try RED = 0.50 on the reference: red contributions decrease, so white and yellow areas change color.", "Use DISCARD to return the tone controls to neutral.", "Choose Blur, Radius = 1. Compare it with Radius = 4 before pressing APPLY FILTER.", "Press Undo to compare against the previous committed result, then Redo to return."),
    )),
    DocTopic("blur", "Blur", (
        paragraph(
            "Gaussian Blur replaces each pixel with a weighted average of nearby pixels. Radius controls how far the neighborhood reaches. Sigma controls how quickly influence falls away from the center."
        ),
        comparison(("reference.png", "Before"), ("blur.png", "Gaussian Blur from KernelFT")),
        note("Blur reduces noise and fine detail together. Apply it conservatively when edges or texture matter."),
        paragraph("RADIUS r creates a (2r + 1) × (2r + 1) neighborhood: radius 1 uses 3 × 3, radius 4 uses 9 × 9. SIGMA X controls the horizontal spread and SIGMA Y the vertical spread. Zero asks the underlying Gaussian routine to derive the spread (Y can follow X). Larger spreads soften broader details. For isolated bright/dark specks, also see Median Blur in More Filters."),
    )),
    DocTopic("sobel-scharr", "Sobel and Scharr", (
        paragraph(
            "Sobel and Scharr measure how quickly brightness changes. A strong change often marks an edge. X emphasizes vertical boundaries; Y emphasizes horizontal boundaries; Scharr Magnitude combines both directions."
        ),
        comparison(("sobel.png", "Sobel X"), ("scharr.png", "Scharr Magnitude")),
        paragraph(
            "These are analysis filters rather than ordinary enhancement filters. Their output is an edge map, so applying them intentionally replaces normal color appearance."
        ),
        paragraph("Sobel KERNEL selects the derivative neighborhood (1, 3, 5 or 7). SCALE multiplies the response. DELTA adds an offset before conversion to visible intensity. THRESHOLD = 0 keeps graded edge strength; a positive threshold turns the response into a black/white map. Scharr uses a fixed derivative kernel and offers DIRECTION X, Y or Magnitude with the same Scale, Delta and Threshold controls."),
        note("Try X on a vertical stripe, then Y on a horizontal stripe. Noise also contains rapid changes, so edge detection can highlight noise as well as useful outlines. These conventional grayscale maps differ from Neural Edge's learned, colored output."),
    )),
    DocTopic("sharpen", "Sharpen Explained", (
        paragraph(
            "A kernel is centered on each pixel. Every matrix value multiplies one neighbor; the products are added to create the output pixel. The center value affects the current pixel, while surrounding positions affect neighbors in matching directions."
        ),
        matrix(
            ((0, -1, 0), (-1, 5, -1), (0, -1, 0)),
            "The center keeps five copies of the current pixel. The four -1 cells subtract the nearest neighbors. Flat regions mostly cancel, while boundaries become stronger. The matrix sum is 1, which helps preserve overall brightness.",
        ),
        paragraph(
            "Increasing the positive center or making negative neighbors stronger increases sharpening, but can create halos, clipped colors, and visible noise. Matrix position matters as much as value."
        ),
        comparison(("reference.png", "Before"), ("sharpen.png", "Sharpen from KernelFT")),
        paragraph("AMOUNT controls the built-in sharpen strength; zero leaves the source unchanged. Start near the default 1 and inspect high-contrast edges. A bright or dark rim around an object is a sharpening halo, not newly recovered detail."),
        matrix(((80, 80, 80), (80, 100, 80), (80, 80, 80)), "Worked example with the sharpen matrix above: 5 × 100 − 80 − 80 − 80 − 80 = 180 for the center output. If all five participating pixels were 80, the result would remain 80. This explains why the filter strengthens differences rather than uniformly brightening every region."),
    )),
    DocTopic("threshold", "Threshold", (
        paragraph(
            "Threshold converts local brightness into two groups, normally black and white. Adaptive Threshold calculates a local decision for each neighborhood, which helps when lighting is uneven."
        ),
        comparison(("reference.png", "Before"), ("threshold.png", "Adaptive Threshold")),
        note("Threshold is intentionally destructive. It is useful for masks, scans and graphic effects, but it does not preserve normal photographic detail."),
        paragraph("METHOD chooses how the local average is measured: Mean weights neighbors equally, Gaussian gives nearby pixels more weight. BLOCK SIZE is an odd neighborhood width (3–51). C is subtracted from that local average to obtain the decision threshold. INVERT swaps the white and black groups; it is enabled by default. With Invert off, a pixel above the local average minus C becomes white; increasing C therefore usually produces more white pixels. With Invert on, the colors reverse."),
        steps("For an unevenly lit scan, begin with Block size 11 and C = 2.", "Compare Mean and Gaussian without changing the other values.", "Increase Block size if small local fluctuations dominate; adjust C to separate marks from the page.", "Use Invert to choose whether the marks or background should be white."),
    )),
    DocTopic("smoothing", "More Smoothing", (
        paragraph("MEDIAN BLUR replaces each channel with the middle value in its neighborhood, instead of an average. It is useful for isolated bright/dark specks because an extreme outlier does not pull the result as strongly. RADIUS 1–15 selects a width of 2r + 1 pixels. Larger values remove larger details as well as noise."),
        matrix(((10, 10, 10), (10, 255, 10), (10, 10, 10)), "An isolated bright speck: the nine values sort to eight 10s followed by 255. The middle value is 10, so a median removes the center speck. Their average is about 37, so an average spreads some brightness into the neighborhood instead."),
        paragraph("BILATERAL FILTER smooths while giving less weight to neighbors whose colors differ strongly. DIAMETER is the odd neighborhood width (1–31); SIGMA COLOR controls how different colors may be before their influence decreases; SIGMA SPACE controls how far influence extends. Larger Sigma color can blur across boundaries; larger Diameter costs more work. This can preserve edges better than ordinary blur, but excessive settings can make texture look flat."),
        paragraph("UNSHARP MASK adds a scaled difference between the source and a blurred version. RADIUS controls that blur's neighborhood, SIGMA its spread (0 derives a value), and AMOUNT the strength of the added difference. THRESHOLD suppresses differences smaller than the chosen intensity, helping avoid sharpening faint noise; 0 processes all differences. It sharpens despite the name 'unsharp', which refers to the blurred copy it uses."),
        steps("On a noisy image, compare Median Blur and Bilateral Filter before applying either.", "For mild sharpening, try Unsharp Mask with a small Radius and moderate Amount.", "Increase Threshold if fine noise is being emphasized. Examine object boundaries for halos before committing."),
    )),
    DocTopic("edge-filters", "More Edge Filters", (
        paragraph("LAPLACIAN detects changes in the image's rate of brightness change, so it can highlight boundaries in several directions. KERNEL selects 1, 3, 5 or 7; SCALE amplifies the response; DELTA offsets it. THRESHOLD 0 retains graded strength, while a positive value produces a binary map. Like Sobel, it operates on grayscale and is sensitive to noise."),
        paragraph("EDGE DETECTION uses Canny to produce thin black/white contours. HIGH THRESHOLD selects strong edges; LOW THRESHOLD allows weaker responses connected to strong edges. Low must remain below High. Lower thresholds generally admit more contours and noise. APERTURE (3, 5 or 7) selects the derivative neighborhood. L2 GRADIENT uses the Euclidean gradient magnitude instead of the simpler absolute-component sum; thresholds may need retuning when you switch it."),
        note("A bright line in an edge map means a detected change, not necessarily an object recognized by the app. If too much texture appears, try gentle blur before detection or increase the thresholds. Each Apply processes the current result, so Undo before comparing a different detector on the original."),
    )),
    DocTopic("color-relief", "Color and Relief", (
        paragraph("GRAYSCALE combines Red, Green and Blue into one brightness value and repeats it in all three output channels. RED WEIGHT, GREEN WEIGHT and BLUE WEIGHT choose their relative contributions, each from 0 to 1. The weights are divided by their total automatically; at least one must be positive. The defaults favor green because a simple equal average is not the same brightness model."),
        note("Example: weights Red = 1, Green = 0, Blue = 0 make a red patch bright and a pure blue patch dark. Equal nonzero weights average all channels equally. These are mixing weights, unlike the Editor's RGB multipliers, which preserve separate color channels."),
        comparison(("reference.png", "Original: compare the blue rectangle and yellow circle"), ("grayscale.png", "Default grayscale weights: colors become different brightness levels")),
        paragraph("EMBOSS creates a raised/engraved appearance from directional differences. ANGLE selects the direction in 45-degree steps. AMOUNT blends the source with the relief response (0 leaves the source, 1 uses the effect; higher values intensify it). OFFSET sets the base intensity of the relief, with 128 near mid-gray. Changing angle can make the same boundary look raised or recessed."),
        paragraph("IDENTITY makes a copy without a filter effect and has no filter parameters. It is useful as a neutral reference; separate tone controls can still alter what you see."),
    )),
    DocTopic("morphology", "Morphology", (
        paragraph("Morphology changes shapes using a small neighborhood called a structuring element. It is easiest to understand on a white shape against black, although this filter also works on color images. SHAPE selects Rectangle, Ellipse or Cross. RADIUS gives a width of 2r + 1 pixels; ITERATIONS repeats the operation and increases its effect."),
        steps("ERODE shrinks bright regions and can remove small bright specks.", "DILATE grows bright regions and can bridge small gaps.", "OPEN erodes then dilates: remove small bright features while roughly preserving larger shapes.", "CLOSE dilates then erodes: fill small dark holes or narrow gaps.", "GRADIENT takes the difference between dilation and erosion to emphasize outlines.", "TOP HAT subtracts an opening from the source to isolate small bright details.", "BLACK HAT subtracts the source from a closing to isolate small dark details."),
        matrix(((0, 0, 0), (0, 1, 0), (0, 0, 0)), "Think of 1 as a white dot. Dilate with a radius-1 rectangular element expands it into a 3 × 3 patch. Erode removes an isolated dot that has no surrounding white support. With a Cross, the influence follows horizontal and vertical neighbors instead of all corners."),
        note("The words grow and shrink refer to bright regions. Invert a binary image and the visual interpretation reverses. Begin with Radius 1 and Iterations 1, especially for thin text or small details."),
        comparison(("threshold.png", "Before: adaptive threshold creates a binary image"), ("morphology.png", "After Dilate: white regions grow; Rectangle, Radius 1, Iterations 1")),
    )),
    DocTopic("gabor", "Gabor Texture", (
        paragraph("Gabor combines a wave pattern with a Gaussian envelope. It responds to repeating structures at a chosen spacing and orientation, such as stripes or fabric texture. It is a texture-analysis effect rather than ordinary photo sharpening."),
        paragraph("LAMBDA is the wave spacing in pixels: larger values seek broader repeating bands. THETA rotates the kernel from 0 to 180 degrees. SIGMA controls the Gaussian spread. PSI shifts the wave's phase (−180 to 180 degrees), changing which parts of a pattern reinforce or cancel. GAMMA changes the envelope's aspect ratio. KERNEL is the odd matrix width (3–101); it must be large enough to represent the chosen wave and spread."),
        steps("Start with the default parameters on a striped texture.", "Change Theta while keeping Lambda fixed to see directional response.", "Then vary Lambda to match broader or finer stripes.", "Inspect the preview: a weak response may mean the chosen spacing or orientation does not match, not that the filter failed."),
        comparison(("reference.png", "Original: examine the diagonal stripes near the bottom"), ("gabor.png", "Default Gabor response: stronger responses appear brighter; this is not an enhanced photo")),
    )),
    DocTopic("zones", "Zones", (
        paragraph(
            "Zone Select applies a normal filter only inside selected grid cells. Preset grids are fast for broad regions. Custom grids provide finer control from 2 up to the maximum configured in Settings."
        ),
        steps(
            "Choose a grid size and paint with the left mouse button.",
            "Start on a selected cell to erase during that stroke.",
            "Use right-drag for a rectangular selection.",
            "Use Clear, All or Invert for large masks.",
            "Apply only after checking the selected border and preview.",
        ),
        note("Lowering the configured maximum never clips an active larger draft. The new limit applies when you choose the next custom size."),
        paragraph("The grid is a selection aid, not a change in image resolution. Presets divide the image into 3 × 3, 5 × 5, 7 × 7 or 9 × 9 cells. CUSTOM GRID plus SET chooses another square division. The selection status reports the current mask. A fine grid allows smaller regions but takes more care to paint."),
        matrix(((0, 0, 0), (0, 1, 1), (0, 1, 1)), "Selection diagram: 1 means selected and 0 means unchanged. Only the lower-right four cells receive the selected filter. The overlay is a guide; it is not painted into the saved image."),
        comparison(("reference.png", "Original image"), ("zone.png", "Grayscale applied only to the four selected cells: upper and left regions retain their color")),
        paragraph("CLEAR removes all selected cells. ALL selects the whole image. INVERT exchanges selected and unselected cells. GRID hides or shows the guide while preserving the mask. FILTER IN SELECTION offers the same filter types and parameter meanings described in this guide; RESET PARAMETERS resets that filter, not the mask."),
        paragraph("APPLY commits the masked filter. APPLY & SAVE commits it and then opens the Gallery save dialog; cancelling that dialog does not undo the applied edit. KERNEL EDITOR switches tools. Zone selection and kernel matrix size are different concepts: a 3 × 3 zone grid divides the entire image into nine regions, while a 3 × 3 kernel examines nine neighboring pixels."),
    )),
    DocTopic("custom-kernels", "Custom Kernels", (
        paragraph(
            "Larger kernels inspect a wider neighborhood. They can create broader blur, edge or sharpening effects, but they also cost more CPU and are easier to make unstable."
        ),
        comparison(
            ("kernel-3.png", "3×3 custom sharpen"),
            ("kernel-5.png", "5×5 wider neighborhood"),
            ("kernel-7.png", "7×7 wider neighborhood"),
        ),
        steps(
            "Begin with Identity or a preset.",
            "Change one cell or one symmetric group at a time.",
            "Check the matrix sum when brightness should remain stable.",
            "Reduce Intensity if the full kernel is too strong.",
        ),
        paragraph("SIZE chooses a 3 × 3, 5 × 5 or 7 × 7 matrix. PRESET replaces the draft matrix with a starting pattern: Identity preserves pixels; Box Blur averages uniformly; Gaussian Blur favors the center; Sharpen boosts differences; Laplacian / Edge detects changes; Emboss produces directional relief; Sobel X/Y and Scharr Horizontal/Vertical emphasize directional transitions. Inspect the resulting cells after changing size or preset."),
        paragraph("Click a matrix cell and enter a finite positive, negative or fractional weight. Arrow keys move between cells and wrap around the matrix edges. The cell status identifies your position. The center aligns with the output pixel; surrounding weights act on corresponding neighbors. Invalid text must be corrected before it can become a valid draft."),
        paragraph("INTENSITY blends the original and kernel result: 0 keeps the source, 0.5 mixes them equally, 1 uses the complete effect. RED/GREEN/BLUE, BRIGHTNESS and CONTRAST adjust the kernel result using the tone meanings described in Editor. APPLY commits; APPLY & SAVE commits then opens the save dialog. ZONE SELECT returns to the regional tool."),
        matrix(((0, 0, 0), (0, 1, 0), (0, 0, 0)), "Safe first experiment: Identity. Only the center contributes, so the output equals the input with neutral tone controls. Change the center to 2 to see multiplication and clipping; return to Identity before trying another pattern. A blur matrix with nine entries of 1/9 has sum 1 and averages the neighborhood; nine entries of 1 would multiply a flat area's brightness by nine."),
        note("The custom kernel is not automatically a normalized blur. A zero-sum edge matrix removes flat areas, and negative responses can clip. Built-in Sobel/Scharr convert signed derivatives to visible magnitudes, so a custom matrix with a similar name need not produce the same displayed output."),
    )),
    DocTopic("history", "History and Keys", (
        paragraph(
            "Apply creates one history entry. Previews, tool selection and parameter typing do not. Undo and Redo reproduce confirmed pixels deterministically. Applying after Undo intentionally replaces the old Redo branch."
        ),
        paragraph(
            "You may apply a new operation to any previous result, including a result produced by another restoration step. Repeated processing can become distorted; KernelFT leaves that creative decision to the user."
        ),
        note("HISTORY EXAMPLE — Open → Blur → Sharpen. Undo returns to Blur. Redo returns to Sharpen. If you Undo and apply Threshold instead, the old Sharpen redo path is replaced. A Gallery save preserves an image, not the entire undo timeline."),
        paragraph("In Editor: Ctrl+Z Undo, Ctrl+Y Redo, Ctrl+S Save. Ctrl+Enter applies the relevant current operation; in Settings it applies preferences, and in Neural Edge it applies an available result to Editor. E, G and D navigate to Editor, Gallery and Docs; Esc goes back and Q quits. Letter navigation is guarded while you type in fields. Read the footer for the shortcuts available on the current page; disabled actions still require an image, a valid draft or a finished job."),
    )),
    DocTopic("gallery", "Gallery and Saving", (
        paragraph(
            "Gallery stores a managed image plus display name, date, format and checksum. Search and filters affect only the index. Opening an item creates an editing document from that saved image."
        ),
        paragraph(
            "SAVE TO GALLERY opens a dialog for NAME, DATE and FORMAT. Name cannot be empty (maximum 200 characters); Date uses YYYY-MM-DD HH:MM:SS. Choose PNG, JPEG or WebP and SAVE, or CANCEL to close without storing the image. The Editor saves the displayed image, so inspect the preview first. Saving does not overwrite the originally opened file."
        ),
        paragraph("SEARCH narrows the index by text. ALL FORMATS restricts it to a format when changed; From and To accept YYYY-MM-DD date limits. Clear these fields to widen the results. The sort selector changes ordering; REFRESH reloads the index. PREV/NEXT move through pages of up to 20 images, and the range/count shows how much of the filtered result is displayed."),
        note("Date filters and NEWEST FIRST / OLDEST FIRST use the editable display date, not Created. Changing DATE can therefore move an item to another page or outside the current filter; clear the date limits or search for its name if it appears to disappear."),
        paragraph("Click an index row to see its thumbnail and details. CREATED records when the item was stored; SIZE is pixel width × height; FORMAT is its encoded type; FILE identifies the managed file. NAME and DATE are editable metadata; edits save automatically after a short delay. The editable date is distinct from Created. Changing the format converts the managed image, rather than merely changing its filename. JPEG can lose detail; PNG is appropriate when you want lossless pixels."),
        paragraph("OPEN IN EDITOR loads the full saved image for editing. OPEN IN NEURAL EDGE loads it into the shared document and opens that workspace; it does not automatically run inference. The small preview in Gallery is only a thumbnail, not the image resolution used for processing."),
        note("DELETE moves the item into the app's TRASH after confirmation. Open TRASH to view these entries, select one and use RESTORE to return it to the normal index. Trash keeps the managed file and does not free disk space; it is not the operating system's recycle bin. Restoring an entry cannot recreate a file removed outside the app."),
        paragraph("Use the [x] boxes to mark several images. SELECT PAGE marks the current page; PREV/NEXT preserve the marked set. CLEAR, changing filters or switching Trash clears the set. MOVE TO TRASH and RESTORE SELECTED act on marked images, independently of the row being previewed. In Trash, DELETE PERMANENTLY removes the selected managed files and records after confirmation; this cannot be undone."),
        paragraph("EXPORT and Alt+E save a file outside KernelFT as PNG, JPEG or WebP. Editor exports the displayed full-resolution image, including the displayed preview; Gallery exports the full saved image, never its thumbnail. Export does not commit edits or change gallery metadata. Existing destinations require confirmation. PNG is lossless; new JPEG/WebP encodings use quality 95. Exporting a gallery file in its existing format copies its encoded bytes without another lossy encoding."),
    )),
    DocTopic("neural-edge", "Neural Edge", (
        paragraph("Neural Edge uses a learned model to estimate where image boundaries are, then copies the source colors onto the kept edges over a black background. It finds edges; it does not invent objects or recover detail that is not in the photo. Open it from the navigation, or use OPEN IN NEURAL EDGE on a Gallery item."),
        steps(
            "Open an image and keep the Balanced interpretation.",
            "Press RUN PREVIEW and wait for the progress bar to finish.",
            "Compare Structural, Balanced and Texture. After the first preview, switching reuses the model result instantly.",
            "APPLY TO EDITOR adds the result to history (Undo works), or EXPORT PNG + CONFIG writes the image plus a JSON describing the run.",
        ),
        paragraph("THE MODEL — KernelFT 1.6 ships Neural Edge Union 512: one ResU-Net (5.08 M parameters) that reads the RGB image together with three classical guides, Sobel, Scharr and Laplacian, computed with fixed normalization. It was trained on 512 px crops and runs on 512 px tiles with 128 px overlap, on the CPU. On 40 human-annotated validation images it scores F1 0.706 with thin lines (2 px tolerance); per-filter models scored the same, so a single model keeps all three."),
        paragraph("INTERPRETATION sets the starting sensitivity for this model: Structural keeps strong, connected contours (threshold 0.90); Balanced is the best overall score on validation (0.85); Texture keeps weaker edges for hair, fabric and foliage (0.70). These values were measured for Union 512; a model you install yourself can carry its own table. The interpretation, its version and the effective values are stored with each operation."),
        paragraph("SENSITIVITY (1–100%) is the same threshold seen from the other side: higher sensitivity keeps weaker edges and also more texture and noise. NOMINAL WIDTH draws 1, 3 or 5 px lines; junctions can be wider. RESET MODE VALUES restores the interpretation's values."),
        note("Small or heavily compressed photos (for example a 480 × 320 JPEG) produce many more edges than the 1280 × 720 photos the model learned from: JPEG blocks and fine grain look like boundaries. Use Structural or lower the sensitivity for those images."),
        note("Installed without AI models? The status line says NOT INSTALLED: run the KernelFT installer again and tick Neural Edge, or load a model in Settings > AI & Models."),
        note("Upgrading: if you used the previous bundled model, KernelFT 1.6 switches you to Union 512 automatically. A model you installed yourself stays selected. The old model remains installed, so existing history entries replay exactly."),
        paragraph("CANCEL stops the active run. APPLY TO EDITOR is available only for a finished result of the current image and settings; changing either requires a new preview. EXPORT PNG + CONFIG is not a Gallery save; save to Gallery from Editor for an indexed copy. Original/Result switches the view, it is not Undo."),
    )),
    DocTopic("neural-reconstruction", "Neural Reconstruction", (
        paragraph("Neural Reconstruction restores a photo from a short written request, for example \"remove the noise\" or \"fix the blur and brighten it\". It runs InstructIR locally: the request is turned into a text embedding (BGE micro) that steers an image restoration network. Everything stays on your computer."),
        steps(
            "Open an image and type what to fix: noise, blur, rain, haze, low light, or color/contrast.",
            "Check the token counter; very long requests are cut at the limit shown.",
            "Press PREVIEW, compare Original, Result and Difference, then APPLY or discard.",
        ),
        paragraph("REQUESTS — The app checks each request before running. Asking to add or remove objects, edit only a region, or anything that is not a restoration is answered with a clear message instead of a guess, and the image is not changed. A request that negates a defect (\"keep the grain\") is respected."),
        paragraph("PLANNER (optional) — With the Qwen3-8B planner installed, a compound request is split into ordered steps (for example denoise, then brighten) and each step runs on the previous result. The plan is checked against your words; if it does not match twice, nothing is changed. The planner runs as a local process on 127.0.0.1 with a one-time key and no file or shell access."),
        note("2× output (upscale) can be previewed and exported, but not applied to the document yet, because history keeps one image size. The maximum input is 2,073,600 pixels (about 1920 × 1080). STOP cancels the run and unloads the models."),
        note("A difference you can measure is not always an improvement you want. Inspect the preview at 100% before applying."),
        note("Installed without AI models? Run the KernelFT installer again and tick Neural Reconstruction; the Qwen planner is part of the Full type or can be ticked in Custom."),
    )),
    DocTopic("settings", "Settings", (
        paragraph(
            "Settings has one shared draft across its categories. APPLY validates and saves all pending preferences, even if you edited more than one category. CANCEL discards that shared draft and restores saved values. Switching category is not the same as applying. The footer indicates unsaved changes."
        ),
        steps(
            "Change the required preferences in one or more categories.",
            "Review them, then APPLY once. Correct any validation error before retrying.",
            "Use CANCEL if you want the previously saved configuration instead.",
            "RESTORE DEFAULTS puts only the current category's defaults into the draft; APPLY is still needed.",
        ),
        paragraph("GENERAL — Startup page selects Editor, Gallery or Docs for the next launch. Remember recent folders controls whether new file-dialog folder locations are recorded; disabling it retains existing folder history. Default gallery export format preselects PNG, JPEG or WebP in future save dialogs, without converting existing images."),
        paragraph("APPEARANCE — Theme previews the selected palette immediately. APPLY persists it and CANCEL restores the saved theme. Theme selection affects colors, not image pixels."),
        paragraph("ZONES & KERNELS — Default custom grid sets the initial square grid dimension for new grids. Maximum custom grid accepts 48–99, and the default must not exceed it. Grid overlay by default controls the initial visibility in new editing sessions. Existing larger drafts and open-document overlays are preserved. These settings do not enlarge the 3 × 3 / 5 × 5 / 7 × 7 kernel matrices."),
        paragraph("PERFORMANCE — AI CPU threads chooses worker parallelism; Auto delegates to runtime defaults. Fewer threads can leave more CPU available for other work but take longer. AI tile size chooses Auto, 256 or 512 pixels for compatible processing paths. The current Thin v2 preset uses fixed 512 px tiles, so this preference does not override that preset. Neither setting is a total application memory cap or a CPU percentage limit. Check the active preset and status rather than assuming a higher value is faster on every device."),
        paragraph("AI & MODELS — Enable Neural Edge controls inference availability and requires a valid installed model. Installed model ID is informational; change the model using LOAD FROM ANOTHER LOCATION or USE MANAGED DEFAULT. The installer validates the model and stores a managed copy; the source/status identifies it. Provider is CPU (ONNX Runtime) in this build, so the disabled selector is not a GPU toggle. Wait for installation to finish before Apply; a failed installation is reported rather than becoming an active model."),
        paragraph("WARNINGS — Hide CPU-cost warning hides the processing-cost note; Hide fidelity warning hides the fidelity note. Uncheck either and Apply to show it again. These options change guidance visibility, not processing quality or resource use."),
        paragraph("RESET — RESTORE ALL SETTINGS asks for confirmation and restores preferences. It does not delete Gallery images or model files. Category RESTORE DEFAULTS is the narrower choice when only one group needs resetting. BACK TO EDITOR navigates away; explicitly Apply or Cancel pending edits rather than treating navigation as a save button."),
        note("Leaving Settings with pending edits offers APPLY AND LEAVE, DISCARD AND LEAVE, or REMAIN IN SETTINGS. The first validates and saves; the second loses the draft; the third keeps it open for review."),
    )),
    DocTopic("updates", "Changelog and Updates", (
        paragraph("CHANGELOG, below Neural Edge, shows the release notes of every installed version. Reading them needs no network connection."),
        paragraph("CHECK FOR UPDATES opens the KernelFT Releases page on GitHub in your browser. KernelFT itself does not contact the network, read browser sessions or store credentials."),
        steps("Open CHECK FOR UPDATES.", "If a newer version is listed, download its Windows x64 installer and every .bin part next to it.", "Save your work, close KernelFT and run the installer. The program folder is reused and your Gallery, settings and models in AppData are kept."),
        paragraph("RECENT THEMES in the main navigation keeps the three most recently applied themes. Applying one moves it to the front; previews enter the list only after Apply."),
        note("The installer includes the Neural Edge model and its runtime. It is not code-signed, so Windows may show an unknown-publisher warning."),
    )),
    DocTopic("privacy", "Privacy and Safety", (
        paragraph("KernelFT works offline. Images, edits, the Gallery and the AI models stay on your computer; nothing is uploaded. The only network action is CHECK FOR UPDATES, which opens your browser."),
        steps(
            "Your original files are never overwritten: Save and Export always write a new file, and exporting over the source image is refused.",
            "Gallery files live in a managed folder; the app only deletes a file that is in Trash and inside that folder.",
            "Installed models are verified by SHA-256 before every use; a modified file is rejected.",
            "Images larger than 120 megapixels are refused when opened, so a tiny malicious file cannot exhaust memory.",
        ),
        note("Paths with accents or non-Latin characters (for example a folder called Imágenes, or a Windows user named José) are supported for opening images and for the Gallery."),
    )),
    DocTopic("performance", "Troubleshooting", (
        paragraph(
            "Large images, dense zone overlays and wide kernels require more CPU and memory. Prefer a coarse grid unless fine boundaries are necessary, and wait for a background Apply to finish before starting another."
        ),
        steps(
            "If a control is disabled, open an image first or wait for the active task.",
            "If a preview is unexpected, discard it or use Undo after applying.",
            "If a dense grid feels slow, hide its overlay while keeping the selection.",
            "If Settings rejects a value, correct that category and retry Apply; the shared draft is not partially saved.",
        ),
        note("Neural Edge requires a compatible model and the runtime provided with this build. PREPARING MODEL is not a completed image result. Check AI & Models if the model is unavailable. A changed source or changed parameters requires a fresh preview before applying or exporting."),
        paragraph("A missing Gallery preview can mean that its managed file was moved or removed outside the app. Refresh cannot reconstruct missing pixels. If the list seems empty, check Search, date/format filters and whether TRASH is active. If an effect seems absent, verify the filter, non-neutral parameters and selected zones; GRID visibility alone does not change the selection."),
        paragraph("Thumbnail and Neural caches reduce repeated work and have bounded storage, but decoded images, processing buffers, model sessions and history also consume memory. Total use depends on resolution and operations. A machine with fewer CPU cores or less RAM may take longer; Auto is not a promise of identical timing. UI theme changes and reading this guide do not change image-processing parameters."),
    )),
)


# What to read first. A paragraph that walks through controls one by one (it starts with the
# control's name in capitals, e.g. "RADIUS r creates ...") is reference material: the page shows
# it collapsed under CONTROL REFERENCE. Curated topics are meant to be read in full.
_CONTROL_PARAGRAPH = re.compile(r"^[A-Z][A-Z0-9&/+×().-]{2,}(?:[ ,][A-Z0-9&/+×().-]{2,})*(?=[ ,—]|$)")
READ_IN_FULL = frozenset({"quick-start", "neural-edge", "neural-reconstruction", "privacy", "updates"})


def _with_reference(topic: DocTopic) -> DocTopic:
    if topic.key in READ_IN_FULL:
        return topic
    blocks = tuple(
        DocBlock("reference", block.text) if block.kind == "paragraph" and index > 0
        and _CONTROL_PARAGRAPH.match(block.text) else block
        for index, block in enumerate(topic.blocks))
    return DocTopic(topic.key, topic.title, blocks, topic.chapter)


# Reading order: each chapter is one group in the index; the guide shows one topic per page.
CHAPTERS = (
    ("Start here", ("quick-start", "pixels-channels", "history")),
    ("Editor and filters", ("editor-parameters", "blur", "sobel-scharr", "sharpen", "threshold", "smoothing",
                            "edge-filters", "color-relief", "morphology", "gabor")),
    ("Zones and kernels", ("zones", "custom-kernels")),
    ("Neural tools", ("neural-edge", "neural-reconstruction")),
    ("Gallery and settings", ("gallery", "settings", "updates")),
    ("Help", ("privacy", "performance")),
)
_BY_KEY = {topic.key: _with_reference(topic) for topic in _UNORDERED_TOPICS}
DOCUMENT_TOPICS = tuple(
    DocTopic(_BY_KEY[key].key, _BY_KEY[key].title, _BY_KEY[key].blocks, chapter)
    for chapter, keys in CHAPTERS for key in keys
)
if {topic.key for topic in DOCUMENT_TOPICS} != set(_BY_KEY) or len(DOCUMENT_TOPICS) != len(_BY_KEY):
    raise RuntimeError("Every documentation topic must belong to exactly one chapter")

DOC_TOPIC_BY_KEY = {topic.key: topic for topic in DOCUMENT_TOPICS}


__all__ = [
    "CHAPTERS",
    "DOC_TOPIC_BY_KEY",
    "DOCUMENT_TOPICS",
    "DocBlock",
    "DocImage",
    "DocTopic",
]
