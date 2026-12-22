import { useEffect, useState } from 'react';
import { useLocation, useSearchParams } from 'react-router';
import { api } from '../../api/client.js';
import EmptyState from '../../components/ui/EmptyState.jsx';
import { vnDate } from '../../utils/datetime.js';
import { formatVND } from '../../utils/format.js';
import '../catalog.css';
import '../promotion-review.css';

const TYPES = {
  REVENUE_SUMMARY: 'Tổng hợp doanh thu',
  TOP_PRODUCTS: 'Sản phẩm bán chạy',
  CATEGORY_BREAKDOWN: 'Doanh thu theo danh mục',
};

function rangeError({ startDate, endDate }) {
  if (!startDate || !endDate) return 'Chọn đủ ngày bắt đầu và ngày kết thúc';
  if (startDate > endDate) return 'Ngày bắt đầu phải trước hoặc bằng ngày kết thúc';
  if ((Date.parse(endDate) - Date.parse(startDate)) / 86400000 + 1 > 366) return 'Khoảng thời gian tối đa 366 ngày';
  return '';
}

function Table({ columns, rows, rowKey }) {
  if (!rows.length) return <EmptyState description="Không có đơn đã thanh toán trong khoảng này." />;
  return (
    <div className="panel table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map(([label]) => (
              <th key={label}>{label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row[rowKey]}>
              {columns.map(([label, render]) => (
                <td key={label}>{render(row)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const NET = 'Doanh thu thuần hàng hóa';
const SHIPPING = 'Phí giao hàng thu từ khách';
const TOTAL = 'Tổng giá trị đơn';

function Report({ report }) {
  const { type, data } = report;
  if (type === 'REVENUE_SUMMARY') {
    const metrics = [
      [NET, formatVND(data.netRevenue), 'report-total-revenue'],
      [SHIPPING, formatVND(data.shippingFee), 'report-shipping-fee'],
      [TOTAL, formatVND(data.orderTotal), 'report-order-total'],
      ['Số đơn', data.orderCount],
      ['Doanh thu thuần trung bình mỗi đơn', formatVND(data.averageOrderValue)],
      ['Tổng giảm giá', formatVND(data.totalDiscount)],
    ];
    return (
      <>
        <div className="metrics">
          {metrics.map(([label, value, testId]) => (
            <div key={label} className="panel metric">
              <div className="muted">{label}</div>
              <div className="serif metric__value" data-testid={testId}>
                {value}
              </div>
            </div>
          ))}
        </div>
        <Table
          rowKey="period"
          rows={data.orderCount ? data.series : []}
          columns={[
            ['Kỳ', (r) => r.period.split('-').reverse().join('/')],
            ['Số đơn', (r) => r.orderCount],
            [NET, (r) => formatVND(r.netRevenue)],
            [SHIPPING, (r) => formatVND(r.shippingFee)],
            [TOTAL, (r) => formatVND(r.orderTotal)],
          ]}
        />
      </>
    );
  }
  const common = [
    ['Số lượng bán', (r) => r.quantitySold],
    [NET, (r) => formatVND(r.netRevenue)],
  ];
  if (type === 'TOP_PRODUCTS') {
    return <Table rowKey="productId" rows={data} columns={[['Sản phẩm', (r) => r.productName], ...common]} />;
  }
  return (
    <Table
      rowKey="categoryId"
      rows={data}
      columns={[['Danh mục', (r) => r.categoryName], ...common, ['Tỷ trọng', (r) => `${r.sharePercent}%`]]}
    />
  );
}

function ReportFilters({ applied, onApply }) {
  const [form, setForm] = useState(applied);
  const [formError, setFormError] = useState('');

  function submit(event) {
    event.preventDefault();
    const found = rangeError(form);
    setFormError(found);
    if (found) return;
    onApply(form);
  }

  const bind = (name) => ({
    className: 'input',
    value: form[name],
    onChange: (e) => setForm((f) => ({ ...f, [name]: e.target.value })),
  });

  return (
    <>
      <form className="panel report-filters" onSubmit={submit} noValidate>
        <label className="field">
          <span className="field__label">Loại báo cáo</span>
          <select data-testid="report-type" {...bind('type')}>
            {Object.entries(TYPES).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span className="field__label">Từ ngày</span>
          <input type="date" data-testid="report-start-date" {...bind('startDate')} />
        </label>
        <label className="field">
          <span className="field__label">Đến ngày</span>
          <input type="date" data-testid="report-end-date" {...bind('endDate')} />
        </label>
        {form.type === 'REVENUE_SUMMARY' && (
          <label className="field">
            <span className="field__label">Nhóm theo</span>
            <select {...bind('groupBy')}>
              <option value="DAY">Ngày</option>
              <option value="MONTH">Tháng</option>
            </select>
          </label>
        )}
        <button type="submit" className="btn" data-testid="report-run">
          Xem báo cáo
        </button>
      </form>
      {formError && (
        <div className="form-error" role="alert">
          {formError}
        </div>
      )}
    </>
  );
}

/** A5 · Báo cáo bán hàng (Admin). Bộ lọc nằm trên URL; biểu đồ làm ở CP4. */
export default function SalesReportPage() {
  const { key: locationKey } = useLocation();
  const [params, setParams] = useSearchParams();
  const applied = {
    type: TYPES[params.get('type')] ? params.get('type') : 'REVENUE_SUMMARY',
    startDate: params.get('startDate') ?? vnDate(-6),
    endDate: params.get('endDate') ?? vnDate(),
    groupBy: params.get('groupBy') === 'MONTH' ? 'MONTH' : 'DAY',
  };
  const query = new URLSearchParams(applied).toString();
  const [run, setRun] = useState(0);
  const [result, setResult] = useState({ key: null, report: null, error: '' });
  const key = `${query}#${run}`;
  const loading = result.key !== key;

  useEffect(() => {
    const controller = new AbortController();
    const current = `${query}#${run}`;
    api(`/admin/reports/sales?${query}`, { signal: controller.signal })
      .then((report) => setResult({ key: current, report, error: '' }))
      .catch((err) => {
        if (err.name !== 'AbortError') setResult({ key: current, report: null, error: err.message });
      });
    return () => controller.abort();
  }, [query, run]);

  function applyFilters(filters) {
    setParams(filters);
    setRun((n) => n + 1);
  }

  return (
    <>
      <ReportFilters key={locationKey} applied={applied} onApply={applyFilters} />
      {loading && <p className="muted">Đang tải báo cáo…</p>}
      {!loading && result.error && (
        <div className="form-error" role="alert">
          {result.error}
        </div>
      )}
      {!loading && result.report && <Report report={result.report} />}
    </>
  );
}
