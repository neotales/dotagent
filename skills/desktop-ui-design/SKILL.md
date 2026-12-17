---
name: desktop-ui-design
description: >-
  Design and review native desktop interfaces across toolkits. Use when creating or refining
  desktop screens, controls, themes, navigation, or interaction states, especially dense
  keyboard-driven applications.
---

# Native Desktop UI Design

Design for repeated, precise use: clear hierarchy, dependable state, and low interaction cost.
Keep every pixel accountable to hierarchy, state, or action with zero decorative bloat.

For Rust/Rune GPU toolkits, see [Rune tactile controls](references/rune-tactile-controls.md).

## Controls

- A button must look actionable at rest; flat text and a flat colored rectangle alone do not
  communicate a tactile control. Use a crisp 1 px contrast border, plus a subtle top highlight or
  small elevation step where the hierarchy warrants it.
- Make rest, hover, active/pressed, focused, and disabled visually distinct. Press should feel
  lower/darker than hover; focus must remain visible independently of pointer position. Disabled
  controls must not look merely hovered.
- Keep optical horizontal and vertical padding balanced. Aim for 28–36 px minimum hit height for
  frequent controls; compact dense controls may be smaller only when the surrounding target remains
  usable.
- Establish explicit primary, secondary, ghost, and destructive button roles. Reserve the accent
  fill for the main action; destructive styling signals consequence, not generic emphasis.

## Surfaces and depth

- Distinguish canvas, recessed navigation/sidebar, elevated panels, inset input wells, and
  floating popovers/modals with luminance steps and hairline dividers.
- Use elevation only to explain stacking or interaction. Prefer spacing, alignment, and divider
  rules over nested rounded cards.
- Inputs should read as inset wells, with a clear edge at rest and an unmistakable focus treatment.

## Dense desktop ergonomics

- Use a master/detail rhythm; add a third pane when it helps scanning or context, not by default.
  Group related toolbar actions and separate groups with spacing or a divider.
- Put filters near the data they affect; keep compact filter chips inline where possible.
- Support keyboard traversal with visible focus rings, predictable order, and discoverable
  shortcuts. Provide a `Cmd/Ctrl+K` command palette for broad command sets.
- Use tabular numerals for IDs, versions, durations, and TTLs. Truncate long values without
  sacrificing layout; expose the full value on focus/hover or through an accessible name.

## Native craft

- Adapt macOS, Adwaita, or Fluent conventions to the host platform and the app's cross-platform
  GPU toolkit. Respect platform key labels, window behavior, system text scaling, and reduced
  motion/contrast preferences when available.
- Meet WCAG AA contrast for text (4.5:1 normal, 3:1 large) and ensure non-text control boundaries
  and states are perceivable. Do not encode state by color alone.
- Every visual element must orient the user, communicate state, or reduce cognitive friction.
  No generic gradients, neon glow shadows, frosted-glass blur everywhere, ornamental badges,
  gratuitous icons, nested-card decoration, or filler copy.

## Verification loop

1. Capture headless screenshots at representative narrow and wide window sizes; inspect both
   light and dark/high-contrast themes where supported.
2. Traverse every control by keyboard. Verify order, visible focus, shortcuts, disabled behavior,
   and modal entry/escape/return paths.
3. Inspect rest, hover, pressed, focused, selected, and disabled states. Check truncation and full
   value reveal, contrast, clipping, and density at both widths.
4. Remove any visual element that fails to explain hierarchy, state, or action.
