# PortfolioLens Design System

## Color Tokens

- **Primary Canvas**: `#090D16` (deep institutional navy-charcoal)
- **Panel Surface**: `#0F1522` (primary analytical surfaces)
- **Elevated Surface**: `#141C2B` (hover rows, active pills, modal headers)
- **Hairline Borders**: `#1E293B` (default) and `#2B3B55` (interactive focus/hover)
- **Text Hierarchy**:
  - Primary: `#F1F5F9`
  - Secondary: `#94A3B8`
  - Muted Metadata: `#64748B`
- **Restrained Accent**: `#14B8A6` (teal-500) / `#2DD4BF` (teal-400 for active states and primary chart series)
- **Semantic Market Values**:
  - Positive: `#34D399` (muted emerald) with `rgba(16, 185, 129, 0.12)` badge surface
  - Negative: `#F87171` (muted coral-red) with `rgba(239, 68, 68, 0.12)` badge surface
  - Hypothetical / Caution: `#FBBF24` (muted amber) with `rgba(245, 158, 11, 0.10)` banner surface

## Typography

- **UI & Headings**: `IBM Plex Sans` (`tracking-tight`, `leading-snug` on headings; constrained `max-w-prose` on explanatory text)
- **Financial Numerals & Tickers**: `IBM Plex Mono` with `font-variant-numeric: tabular-nums` on every price, weight, return, date, and metric cell

## Layout, Spacing & Radii

- **Spacing Rhythm**: Strict 4pt/8pt multiples (`gap-3`, `gap-4`, `gap-6`, `p-4`, `p-5`, `p-6`)
- **Border Radius**: Restrained `rounded-md` (`6px`) for panels/inputs/buttons and `rounded-sm` (`4px`) for status badges
- **Elevation**: Zero heavy drop shadows; structural hierarchy established via `1px` borders and surface tone stepping
