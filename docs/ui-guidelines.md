# UI Guidelines & Design System

> UI library research and Design Token specification for the **Online Clothing Shop Management System** (CP0 — December 15, 2026).
> Owner: Tran Ngoc Tuan (Design System UI & Catalog/Inventory Module).

---

## 1. UI Library Research & Selection

The frontend is built with **React 19 + Vite** (ADR 001), covering 16 screens across both the customer-facing **Storefront** and the Staff/Admin **Operations Portal**.

### Quick Comparison

| Criteria | Tailwind CSS v4 + Lucide Icons | MUI (Material UI) | Ant Design |
|---|---|---|---|
| React 19 + Vite compatibility | Excellent, minimal configuration | Good, heavier bundle size | Occasional peer-dependency delays |
| Fashion storefront customization | Maximum flexibility, editorial feel | Hard to override Material aesthetics | Admin-oriented, less suited for retail |
| Development speed (Deadline: Dec 22) | Fast, easy to standardize via shared components | Moderate | Fast for data tables |
| Responsive (375px → Desktop) | Built-in mobile-first utilities (`sm:`, `md:`, `lg:`) | Good | Good |

### Final Decision
- **Styling:** **Tailwind CSS** (configured via `@tailwindcss/vite` for Vite 8).
- **Icons:** **Lucide React (`lucide-react`)** — lightweight, clean stroke icons matching a modern clothing store aesthetic.
- **Toast / Notifications:** **React Hot Toast** or **Sonner** — lightweight feedback for cart updates, profile saves, and stock adjustments.
- **Charts (for A5 - SalesReportPage):** **Recharts** — React-native, responsive charting library.

---

## 2. Design Tokens (Color, Typography, Spacing)

> **Updated December 20, 2026 — "Editorial" direction.** The storefront and the Operations Portal share one warm, editorial look: cream background, serif display type, square-ish corners and a single rust accent. Chosen from two prototyped directions (Editorial vs. Clean Retail); the 16 hi-fi screens in report section 4.4.1 (`docs/report/media/image38.png` – `image53.png`) are the visual reference. The previous token set (white + Gray 900 + Amber 700, Inter) is superseded.

### 2.1. Color Palette

| Token | Hex Value | Usage |
|---|---|---|
| `--color-bg` | `#F7F3EE` (Cream) | Page background (Storefront, Auth, Operations sidebar) |
| `--color-surface` | `#FFFDF9` | Cards, panels, inputs, dialogs |
| `--color-sunken` | `#EFE8DF` | Hover fills, read-only inputs, secondary surfaces |
| `--color-ink` | `#1C1917` (Stone 900) | Primary text, headings, primary buttons, footer, active nav |
| `--color-ink-2` | `#44403C` (Stone 700) | Primary button hover, form labels |
| `--color-muted` | `#78716C` (Stone 500) | Secondary text, captions, placeholders, table headers |
| `--color-line` | `#E4DBD0` | Hairline borders of cards, tables and dividers |
| `--color-line-strong` | `#CFC3B4` | Input borders, pills, swatch outlines |
| `--color-accent` | `#9A3412` (Rust) | Eyebrow labels, promotions, discount lines, low-stock, highlighted chart bar |
| `--color-success` | `#3F6B3A` on `#E5EEDF` | `DELIVERED`, `ACTIVE`, `PAID`, in stock |
| `--color-warning` | `#A16207` on `#F7ECD2` | `PENDING` |
| `--color-info` | `#3B5675` on `#E3E9F0` | `CONFIRMED` |
| `--color-shipping` | `#5B4A7A` on `#ECE6F3` | `SHIPPING` |
| `--color-danger` | `#B91C1C` on `#F8E1DD` | Validation errors, destructive actions, `CANCELLED`, out of stock |

Status badges are pills: tinted background + dark text of the same hue + a 6px dot. Never place colored text on another color's tint.

### 2.2. Typography
- **Display / headings:** `Playfair Display` (400, italic for captions), fallback `Georgia, serif`. Logo "AURA WEAR" uses the serif with `letter-spacing: 0.22em`.
- **Body / UI:** `Be Vietnam Pro` (400, 500, 600), fallback `system-ui, sans-serif`. Both fonts ship full Vietnamese diacritics.
- **Type Scale:**
  - `Hero (HomePage)`: `72px / 1.04`, serif 400
  - `H1 (Page Title)`: `48px` storefront, `28px` Operations Portal, serif 400
  - `H2 (Section Title)`: `24px – 40px`, serif 400
  - `Panel title`: `20px`, serif 400
  - `Body`: `14px / 1.55`, sans 400; `Label`: `13px`, sans 500
  - `Eyebrow`: `12px`, uppercase, `letter-spacing: 0.18em`, accent color
  - `Table header`: `12px`, uppercase, `letter-spacing: 0.06em`, muted

### 2.3. Spacing, Border Radius & Breakpoints
- **Spacing Grid:** Multiples of `4px` (`4, 8, 12, 16, 24, 32, 48, 64px`). Storefront side padding `48px`, max container width `1280px`.
- **Border Radius:** `4px` for buttons, inputs, panels and dialogs; `999px` for pills and badges; product image tiles are square-cornered (`0`).
- **Controls:** height `44px` (`34px` small); primary button = ink fill, secondary = ink outline on transparent.
- **Product imagery:** product shot centered on a soft tinted tile (`3:4` in grids, `4:5` on the product page).
- **Motion:** `cubic-bezier(0.23, 1, 0.32, 1)` for hover/press (≤ 300ms), `scale(0.98)` on press, no motion under `prefers-reduced-motion`.
- **Responsive Breakpoints (CP3 criteria: 375px Mobile & Desktop):**
  - Mobile: `< 640px` (2 product columns, hamburger menu, search under the header, filters in a drawer)
  - Tablet (`md`): `>= 768px` (3 product columns)
  - Desktop (`lg` / `xl`): `>= 1024px` / `>= 1280px` (4 product columns, `1280px` max container width)
- **Operations Portal:** fixed `240px` left sidebar on cream; content on `#FBF9F6` with surface panels; items reserved to Admin (Promotions, Reports) are hidden for Staff.

---

## 3. Shared UI Components (`frontend/src/components/ui/`)

All team members should reuse the following base components to maintain visual consistency across all 16 screens:

1. **`Button`**: Supports `variant` (`primary`, `secondary`, `outline`, `danger`), `size` (`sm`, `md`, `lg`), `loading`, and `disabled` states.
2. **`Input` / `Select` / `Textarea`**: Built-in `label`, `error` message display, and `*` indicator for mandatory fields (Section 4.4.2).
3. **`Modal` / `ConfirmDialog`**: Used for Logout Confirmation (U3), Product Form (A1), and Promotion Form (A4).
4. **`Badge` / `StatusTag`**: Pill tags (tint + dot, see 2.1) for for `PENDING`, `CONFIRMED`, `SHIPPING`, `DELIVERED`, `CANCELLED`, `ACTIVE`, `INACTIVE`, and `LOW_STOCK`.
5. **`Table` & `Pagination`**: Shared data tables for Operations Portal screens (`/manage/*`) and Order History (`/orders`).
6. **`ProductCard`**: Displays product thumbnail, title, formatted VND price, stock status, and quick-view / Try-On trigger (reused in `HomePage`, `ProductCatalogPage`, and `RecommendationSection`).
7. **`EmptyState` & `LoadingSpinner`**: Consistent feedback for empty search results and pending API requests.

---

## 4. i18n (VI/EN), Formatting & Accessibility (NFR Section 3.5)

- **Internationalization (i18n):**
  - Implemented via `i18next` + `react-i18next` (or a lightweight React Context backed by `locales/vi.json` and `locales/en.json`).
  - A `VI | EN` language switcher is anchored in the Header, with user preference persisted in `localStorage`.
  - All static UI labels must use `t('key')` instead of hardcoded strings.
- **Currency Formatting (VND):**
  - Backend returns integer VND amounts (e.g., `350000`).
  - Frontend uses a shared `formatVND(amount)` helper (`Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' })`) to render `350.000 ₫`.
- **Date & Time Formatting:** `DD/MM/YYYY HH:mm` for Vietnamese locale and `YYYY-MM-DD HH:mm` for English locale.
- **Accessibility (WCAG 2.1 Basics):**
  - Every product image must include a descriptive `alt` attribute.
  - Every form input must be paired with an explicit `<label htmlFor="...">`.
  - Full keyboard navigation support (`Tab`, `Enter`, and `Esc` to close modals).