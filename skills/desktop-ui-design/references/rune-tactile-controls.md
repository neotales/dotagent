# Rune: tactile controls

Verified against Rune commit `761fd13` (`anomalyco/rune`). This reference records those APIs, not a
promise that another Rune version has identical signatures.

## Available primitives

- `El` styling includes `.fill`, `.border(width, color)`, `.border_sides`, `.border_gradient`,
  `.radius`, `.gradient(top, bottom)`, `.box_shadow(Shadow)`, and `.outline(width, offset, color)`.
- Interactive paint includes `.hover(color)`, `.press(color)`, `.hover_fill`, `.press_fill`,
  `.hover_border`, `.press_border`, `.press_scale`, and `.press_offset`.
- Keyboard focus is `.focus_ring(width, offset, color)`; make elements focusable and expose
  selection/state semantics as appropriate.
- Layout offers `.padding`, `.px`, `.py`, and per-side padding builders. Text supports
  `.font(TextStyle)`, `.truncate()`, and `help_when_truncated`.
- `rune-kit::Button` provides `Neutral`, `Danger`, `Warning`, `Outline`, `Contrast`, `Submit`,
  `Ghost`, muted/faint ghost, and loading variants. Its control sizes are 16, 20, 24, 28, and
  36 points; regular is 24. Neutral/contrast skins may use elevation, and contrast/submit may use
  a two-color sheen. Hover/pressed overlays and focused/disabled states are painted by the kit.
- `Kit` exposes semantic surface, text, border, hover/pressed, focus, elevation, radius, and
  typography tokens. `Kit::interactive` and `Kit::elevate` are public helpers.

## Practical recipes

### Buttons

Prefer `rune_kit::Button` variants over hand-painted clickable rectangles. Assign one `Contrast`
or `Submit` primary action, `Outline`/`Neutral` secondary actions, `Ghost` for low-emphasis
toolbar actions, and `Danger` only for destructive actions. Choose `control_size` deliberately;
use `Large`/`ExtraLarge` where a 28–36 pt target is appropriate. Provide icon-button accessible
labels and shortcut/help text when useful.

If constructing a custom `El`, give it a visible base fill and 1 pt border, then attach hover and
press styling, a 2 pt focus ring, and a modest radius. Keep the pressed fill distinct from hover.
Avoid gradients and shadows on every control; Rune supports them, but they need a hierarchy reason.

### Inputs

Use `TextInput`/kit field controls so editing, focus, selection, and accessibility behavior are
retained. Rune kit's `Elevation::with_input` allows an input-specific shadow stack; its documented
dark-theme treatment is a light inset/ring rather than a drop shadow. Keep the field fill distinct
from its parent surface, add a visible border, and rely on a high-contrast focus ring rather than
changing only the placeholder color.

### Lists and navigation rows

Make rows focusable and interactive, with a restrained hover fill and an explicit selected fill.
Use a 1 pt border only when it helps separate selected/current rows; a narrow leading selection
rail can be built from an `El` with `.fill(...)` and fixed width, without wrapping every row in a
card. Add `.focus_ring(2.0, 1.0, kit.c.border_focus)` and preserve keyboard selection semantics.
Keep row heights and padding consistent; provide enough hit area for frequent navigation.

### Avoid washed-out themes

Do not map every surface role to one nearly identical color. Give canvas, sidebar, raised panel,
input, and popover tokens measurable luminance differences. Check `border_muted`, `border_base`,
`border_strong`, and `border_focus` against both dark and light backgrounds; test hover and
pressed overlays on each surface they cover. For transparent overlay colors on a non-default blend
mode, use `Kit::on`/`Kit::alpha` rather than assuming they composite identically.

## Avoiding flat surface defaults

A common theme mistake in Rune desktop apps is mapping `bg_base` to both the list pane and
unselected sidebar rows while also assigning the chosen `surface` token to `layer_01`, neutral
button fills, and raised surface roles, leaving other surface steps to automatic palette
derivation. That compresses visible depth and weakens hover/selection contrast. Strengthen token
separation across canvas, sidebar, raised panels, and active/selected states rather than adding
extra wrapper boxes.
