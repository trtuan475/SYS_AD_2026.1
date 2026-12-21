// Icon nét mảnh (stroke 1.6). Khi design system có lucide-react thì thay dần bằng icon của thư viện.
const PATHS = {
  search: 'M11 4a7 7 0 1 0 0 14a7 7 0 0 0 0-14z M21 21l-5-5',
  user: 'M12 12a4 4 0 1 0 0-8a4 4 0 0 0 0 8z M4 21c0-4 4-6 8-6s8 2 8 6',
  bag: 'M6 7h12l1 14H5L6 7z M9 7a3 3 0 0 1 6 0',
  menu: 'M4 7h16 M4 12h16 M4 17h16',
  x: 'M6 6l12 12 M18 6L6 18',
  package: 'M12 3l8 4.5v9L12 21l-8-4.5v-9z M4 7.5l8 4.5l8-4.5 M12 12v9',
  logout: 'M15 4h4v16h-4 M10 8l-4 4l4 4 M6 12h10',
  grid: 'M4 4h7v7H4z M13 4h7v7h-7z M4 13h7v7H4z M13 13h7v7h-7z',
  box: 'M4 7h16v13H4z M4 7l2-3h12l2 3 M10 11h4',
  layers: 'M12 3l9 5l-9 5l-9-5z M3 13l9 5l9-5',
  receipt: 'M6 3h12v18l-3-2l-3 2l-3-2l-3 2z M9 8h6 M9 12h6',
  tag: 'M3 12V3h9l9 9l-9 9z M7.5 7.5h.01',
  chart: 'M4 20V10 M10 20V4 M16 20v-7 M22 20H2',
  upload: 'M12 16V4 M7 9l5-5l5 5 M4 16v4h16v-4',
  eye: 'M2 12s4-7 10-7s10 7 10 7s-4 7-10 7S2 12 2 12z M12 9a3 3 0 1 0 0 6a3 3 0 0 0 0-6z',
  eyeOff: 'M3 3l18 18 M10.6 5.1A10 10 0 0 1 12 5c6 0 10 7 10 7a17 17 0 0 1-3.2 3.9 M6.6 6.6C3.8 8.3 2 12 2 12s4 7 10 7a9.7 9.7 0 0 0 5.4-1.6 M9.9 9.9a3 3 0 0 0 4.2 4.2',
  check: 'M5 12l5 5L20 7',
  dot: 'M12 11.5a.5.5 0 1 0 0 1a.5.5 0 0 0 0-1z',
  hanger: 'M12 7a2 2 0 1 1 2-2 M12 7v2 M12 9L3 16h18z',
  right: 'M5 12h14 M13 6l6 6l-6 6',
  down: 'M6 9l6 6l6-6',
};

export default function Icon({ name, size = 18, className, style }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={className}
      style={{ flex: 'none', ...style }}
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
