// API trả giờ UTC, có thể không kèm múi giờ; người dùng xem và nhập theo giờ Việt Nam (UTC+7).
const VN_OFFSET_MS = 7 * 60 * 60 * 1000;

export function parseApiDate(value) {
  return new Date(/(Z|[+-]\d{2}:?\d{2})$/.test(value) ? value : `${value}Z`);
}

const dateTimeFormat = new Intl.DateTimeFormat('vi-VN', {
  dateStyle: 'short',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});

const enDateTimeFormat = new Intl.DateTimeFormat('en-GB', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
  timeZone: 'Asia/Ho_Chi_Minh',
});

export function formatDateTime(value, language = 'vi') {
  if (!value) return '—';
  const date = parseApiDate(value);
  if (language !== 'en') return dateTimeFormat.format(date);
  const { year, month, day, hour, minute } = Object.fromEntries(
    enDateTimeFormat.formatToParts(date).map(({ type, value }) => [type, value]),
  );
  return `${year}-${month}-${day} ${hour}:${minute}`;
}

/** Giá trị API → giá trị của <input type="datetime-local"> theo giờ Việt Nam. */
export function toVnInput(value) {
  return value ? new Date(parseApiDate(value).getTime() + VN_OFFSET_MS).toISOString().slice(0, 16) : '';
}

export function fromVnInput(value) {
  return `${value}:00+07:00`;
}

/** Ngày Việt Nam dạng YYYY-MM-DD, lệch `days` ngày so với hôm nay. */
export function vnDate(days = 0) {
  return new Date(Date.now() + VN_OFFSET_MS + days * 86400000).toISOString().slice(0, 10);
}
