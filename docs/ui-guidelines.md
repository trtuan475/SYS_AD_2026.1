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

The visual direction prioritizes a clean, minimalist fashion aesthetic with high text contrast meeting **WCAG 2.1 AA** accessibility standards (NFR Section 3.5).

### 2.1. Color Palette

| Token | Hex Value | Usage |
|---|---|---|
| `--color-primary` | `#111827` (Gray 900) | Primary CTAs, headings, dark navigation bars |
| `--color-primary-hover` | `#374151` (Gray 700) | Hover state for primary buttons |
| `--color-accent` | `#B45309` (Amber 700) | Promotional highlights, discount tags, sale badges |
| `--color-bg` | `#FFFFFF` | Primary background (Storefront & Cards) |
| `--color-bg-subtle` | `#F9FAFB` (Gray 50) | Secondary surfaces, Operations Portal background, filter panels |
| `--color-border` | `#E5E7EB` (Gray 200) | Borders for cards, inputs, and tables |
| `--color-text` | `#111827` (Gray 900) | Primary body text |
| `--color-text-muted` | `#6B7280` (Gray 500) | Secondary descriptions, placeholders, timestamps |
| `--color-success` | `#15803D` (Green 700) | `DELIVERED`, `ACTIVE`, `PAID`, and In-Stock statuses |
| `--color-warning` | `#B45309` (Amber 700) | `PENDING`, `SHIPPING`, and Low-Stock warnings |
| `--color-danger` | `#B91C1C` (Red 700) | Form validation errors, destructive actions, `CANCELLED`, Out-of-Stock |

### 2.2. Typography
- **Font Family:** `Inter` (full Vietnamese & English diacritic support) with fallback `system-ui, sans-serif`.
- **Type Scale:**
  - `H1 (Page Title)`: `28px / 36px` (`text-2xl` or `text-3xl`), `font-semibold`
  - `H2 (Section Title)`: `20px / 28px` (`text-xl`), `font-semibold`
  - `H3 (Card Title)`: `16px / 24px` (`text-base`), `font-medium`
  - `Body`: `14px / 20px` (`text-sm`), `font-normal`
  - `Caption / Label`: `12px / 16px` (`text-xs`), `font-medium`

### 2.3. Spacing, Border Radius & Breakpoints
- **Spacing Grid:** Multiples of `4px` (`4, 8, 12, 16, 24, 32, 48px`).
- **Border Radius:**
  - Inputs, Buttons, Badges: `6px` (`rounded-md`)
  - Product Cards, Modals, Panels: `8px` (`rounded-lg`)
- **Responsive Breakpoints (CP3 criteria: 375px Mobile & Desktop):**
  - Mobile: `< 640px` (1–2 product columns, collapsible filter drawer)
  - Tablet (`md`): `>= 768px` (3 product columns)
  - Desktop (`lg` / `xl`): `>= 1024px` / `>= 1280px` (4 product columns, `1280px` max container width)

---

## 3. Shared UI Components (`frontend/src/components/ui/`)

All team members should reuse the following base components to maintain visual consistency across all 16 screens:

1. **`Button`**: Supports `variant` (`primary`, `secondary`, `outline`, `danger`), `size` (`sm`, `md`, `lg`), `loading`, and `disabled` states.
2. **`Input` / `Select` / `Textarea`**: Built-in `label`, `error` message display, and `*` indicator for mandatory fields (Section 4.4.2).
3. **`Modal` / `ConfirmDialog`**: Used for Logout Confirmation (U3), Product Form (A1), and Promotion Form (A4).
4. **`Badge` / `StatusTag`**: Standardized visual tags for `PENDING`, `CONFIRMED`, `SHIPPING`, `DELIVERED`, `CANCELLED`, `ACTIVE`, `INACTIVE`, and `LOW_STOCK`.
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