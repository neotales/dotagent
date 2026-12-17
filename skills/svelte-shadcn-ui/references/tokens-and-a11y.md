# Tokens and accessibility contract

## Semantic CSS custom properties

Define one root token contract across light, dark, and high-contrast themes:

| Token                    | Semantic role                                                 |
| ------------------------ | ------------------------------------------------------------- |
| `--ui-bg-canvas`         | Page / app shell background                                   |
| `--ui-bg-surface`        | Cards, nav bars, sidebars, primary containers                 |
| `--ui-bg-elevated`       | Popovers, hover rows, raised panels, inline code surface      |
| `--ui-bg-sunken`         | Code blocks, inset logs, sunken input wells                   |
| `--ui-bg-scrim`          | Modal backdrop scrim                                          |
| `--ui-border-subtle`     | Hairline dividers inside surfaces                             |
| `--ui-border-default`    | Standard `1px` card, input, and sidebar borders               |
| `--ui-border-strong`     | Active control borders and high-emphasis dividers             |
| `--ui-text-primary`      | Headings and primary body copy                                |
| `--ui-text-secondary`    | Body subcopy and secondary UI labels                          |
| `--ui-text-muted`        | Captions, metadata, placeholders (`>= 4.5:1` on canvas/panel) |
| `--ui-accent-solid`      | Primary action fill (`>= 5.0:1` with `--ui-text-on-accent`)   |
| `--ui-accent-hover`      | Primary action hover fill                                     |
| `--ui-accent-text`       | Prose links and inline accent text (`>= 5.0:1` on canvas)     |
| `--ui-accent-tint`       | Selected nav item, active pill, subtle badge fill             |
| `--ui-text-on-accent`    | Foreground text/icon inside `--ui-accent-solid`               |
| `--ui-focus-ring`        | `:focus-visible` `2px` outline color (`>= 3.0:1`)             |
| `--ui-status-success`    | Verified / healthy semantic foreground (plus `-tint`)         |
| `--ui-status-warn`       | Pending / warning semantic foreground (plus `-tint`)          |
| `--ui-status-danger`     | Error / destructive semantic foreground (plus `-tint`)        |
| `--ui-status-info`       | Informational state foreground (plus `-tint`)                 |

## Tailwind v4 `@theme inline` binding

Map Tailwind v4 and `shadcn-svelte` semantic variables once in `src/app.css`:

```css
@import "tailwindcss";

:root,
.dark {
  /* Override shadcn-svelte init starter chart tokens so cyan does not linger on var(--chart-2) */
  --chart-1: oklch(0.66 0.17 55);
  --chart-2: oklch(0.55 0.14 148);
  --chart-3: oklch(0.52 0.19 266);
  --chart-4: oklch(0.56 0.21 15);
  --chart-5: oklch(0.54 0.22 293);
}

@theme inline {
  --font-sans: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;

  --color-background: var(--ui-bg-canvas);
  --color-foreground: var(--ui-text-primary);
  --color-card: var(--ui-bg-surface);
  --color-card-foreground: var(--ui-text-primary);
  --color-popover: var(--ui-bg-elevated);
  --color-popover-foreground: var(--ui-text-primary);
  --color-primary: var(--ui-accent-solid);
  --color-primary-foreground: var(--ui-text-on-accent);
  --color-secondary: var(--ui-bg-elevated);
  --color-secondary-foreground: var(--ui-text-primary);
  --color-muted: var(--ui-bg-elevated);
  --color-muted-foreground: var(--ui-text-muted);
  --color-accent: var(--ui-accent-tint);
  --color-accent-foreground: var(--ui-text-primary);
  --color-destructive: var(--ui-status-danger);
  --color-border: var(--ui-border-default);
  --color-input: var(--ui-border-strong);
  --color-ring: var(--ui-focus-ring);

  /* Explicit OKLCH chart slots bound to the overridden root tokens */
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-5: var(--chart-5);
}
```

## OKLCH palette discipline

- Express perceptual color scales in `oklch(L C H)` so dark and light ramps preserve predictable
  lightness (`L`) and chroma (`C`) across hue shifts.
- Guard disallowed hue bands in tests if your brand forbids specific ranges (for example,
  scanning `#hex`, `rgb()`, `hsl()`, and `oklch()` literals with `C >= 0.05` / `S >= 15%` against
  forbidden hue intervals, plus banning unwanted Tailwind color utility classes).
- Self-host fonts (`@fontsource/ibm-plex-sans`, `@fontsource/jetbrains-mono`) with
  `font-display: swap` rather than relying on external font CDNs.

## Verification checklist

1. `svelte-kit sync && svelte-check --tsconfig ./tsconfig.json && tsc --noEmit` passes.
2. `prettier --check .` (with `prettier-plugin-svelte` + `prettier-plugin-tailwindcss`) and
   `eslint .` (`eslint-plugin-svelte` + `typescript-eslint`) pass cleanly.
3. Component/page tests run `axe-core` (`vitest-axe`) across both `data-theme="light"` and
   `data-theme="dark"` states.
4. Color-lint test verifies no unmapped starter tokens or forbidden palette hues remain.
