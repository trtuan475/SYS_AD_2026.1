const vnd = new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND', maximumFractionDigits: 0 });

/** 350000 → "350.000 ₫" (ui-guidelines.md mục 4). */
export function formatVND(amount) {
  return vnd.format(amount ?? 0);
}
