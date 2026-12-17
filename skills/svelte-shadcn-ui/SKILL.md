---
name: svelte-shadcn-ui
description: >-
  Build accessible SvelteKit web UIs with Tailwind CSS v4, shadcn-svelte, OKLCH design tokens,
  and light/dark theme parity. Use when scaffolding Svelte 5 apps, adding UI components, wiring
  theme tokens, or auditing contrast and keyboard accessibility.
---

# SvelteKit + Tailwind v4 + shadcn-svelte UI

Use `shadcn-svelte` copy-in primitives and semantic CSS design tokens so every screen inherits
accessible keyboard/focus behavior, consistent surface depth, and verified light/dark contrast.

For the full semantic token table, `@theme inline` CSS block, and accessibility verification gates,
see [Tokens and accessibility contract](references/tokens-and-a11y.md).

## Component discipline

- **Default to `shadcn-svelte` primitives.** Initialize `shadcn-svelte` (`components.json`,
  `bits-ui`, `tailwind-variants`, `tw-animate-css`, `clsx`, `tailwind-merge`) and use its
  copy-in components for buttons, inputs, forms, dialogs, sheets, tabs, selects, switches,
  checkboxes, cards, badges, tables, tooltips, popovers, dropdowns, alerts, and toasts.
- **Never hand-roll standard controls.** Replacing a dialog, select, or popover with an ad-hoc
  `<div>` drops focus trapping, Escape handling, and ARIA relationships. Reserve custom components
  for genuinely domain-specific visuals (charts, canvases, custom visualizers).
- **Use Svelte 5 runes cleanly.** Enforce `runes: true` for project files and run `svelte-check`
  plus `eslint-plugin-svelte` to catch navigation and reactivity issues.

## Tailwind v4 and semantic tokens

- **Configure Tailwind v4 via `@tailwindcss/vite` and `@theme inline`**, not legacy
  `tailwind.config.js`.
- **Bind `shadcn-svelte` tokens to semantic CSS custom properties once** in `src/app.css` so utility
  classes (`bg-card`, `text-muted-foreground`, `border-border`, `ring-ring`) and `shadcn-svelte`
  components share one source of truth.
- **Audit starter chart and accent tokens on init.** `shadcn-svelte init` emits default OKLCH
  chart colors (such as cyan-range `--chart-2` values) in `:root` and `.dark` alongside
  `@theme inline` mappings; immediately override both `:root`/`.dark` `--chart-1..5` and
  `@theme inline` `--color-chart-*` so starter cyan does not linger on `var(--chart-2)`.

## Light/dark parity and zero-FOUC boot

- **Keep `data-theme` and `color-scheme` synchronized.** Pair `:root[data-ui-theme="<id>"]` with
  `data-theme="dark"` or `data-theme="light"` and `color-scheme: dark | light`.
- **Resolve preference before first paint.** Run a small inline `<head>` script to apply the
  stored theme (or `prefers-color-scheme` when set to `system`) before body paint so users never
  see a dark/light flash.
- **Maintain surface step parity across modes.** Both dark and light palettes need distinct steps
  for canvas, surface, elevated, sunken, and scrim, plus matching subtle/default/strong borders
  and status foreground/tint pairs.

## WCAG 2.2 AA contrast and craft

- Body and muted UI text: **`>= 4.5:1`** (`>= 7.0:1` in high-contrast variants).
- Primary action fills (`--accent-solid` vs `--text-on-accent`) and prose links: **`>= 5.0:1`**.
- Focus rings (`:focus-visible` `2px` outline) and non-text control boundaries: **`>= 3.0:1`**.
- Enable `font-variant-numeric: tabular-nums` on tables, timestamps, metrics, and code gutters.
- Reject decorative bloat: prefer flat surface stepping and crisp `1px` hairlines over neon glows,
  gratuitous glass blur, or gradient-clipped headings.
