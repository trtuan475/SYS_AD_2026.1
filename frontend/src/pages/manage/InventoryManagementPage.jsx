import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api } from '../../api/client.js';
import Badge from '../../components/ui/Badge.jsx';
import EmptyState from '../../components/ui/EmptyState.jsx';
import Pagination from '../../components/ui/Pagination.jsx';
import { useLocale } from '../../locales/CatalogLocale.jsx';
import '../catalog.css';

const LOW_STOCK_THRESHOLD = 5;

export default function InventoryManagementPage() {
  const { language, t } = useLocale();
  const [lowStockOnly, setLowStockOnly] = useState(false);
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);
  const [result, setResult] = useState(null);
  const [drafts, setDrafts] = useState({});
  const [savingId, setSavingId] = useState(null);

  const fetchKey = `${lowStockOnly}|${page}|${reloadKey}`;

  useEffect(() => {
    const controller = new AbortController();
    const qs = new URLSearchParams({
      lowStockOnly: String(lowStockOnly),
      threshold: String(LOW_STOCK_THRESHOLD),
      page: String(page),
      limit: '20',
    });

    api(`/inventory?${qs}`, { signal: controller.signal })
      .then((res) => {
        setResult({ key: fetchKey, ...res });
        const nextDrafts = {};
        for (const item of res.data ?? []) nextDrafts[item.variantId] = String(item.quantity);
        setDrafts(nextDrafts);
      })
      .catch((err) => {
        if (err.name === 'AbortError') return;
        setResult({ key: fetchKey, failed: true, data: [] });
      });

    return () => controller.abort();
  }, [fetchKey, lowStockOnly, page]);

  const loading = result?.key !== fetchKey;

  async function onUpdateStock(item) {
    const raw = (drafts[item.variantId] ?? '').trim();
    if (raw === '') {
      toast.error(t('inventory.quantityRequired'));
      return;
    }
    const qty = Number(raw);
    if (!Number.isInteger(qty) || qty < 0) {
      toast.error(t('inventory.quantityInvalid'));
      return;
    }
    setSavingId(item.variantId);
    try {
      const updated = await api(`/inventory/${item.variantId}`, {
        method: 'PATCH',
        body: { quantity: qty },
      });
      setResult((prev) =>
        prev
          ? { ...prev, data: prev.data.map((r) => (r.variantId === item.variantId ? updated : r)) }
          : prev,
      );
      setDrafts((d) => ({ ...d, [item.variantId]: String(updated.quantity) }));
      toast.success(t('inventory.updated', { id: item.variantId }));
    } catch (err) {
      const errorKey = err.code === 'STOCK_BELOW_RESERVED'
        ? 'inventory.belowReserved'
        : err.code === 'NOT_FOUND' ? 'inventory.notFound' : 'inventory.updateError';
      toast.error((language === 'vi' && err.message) || t(errorKey));
    } finally {
      setSavingId(null);
    }
  }

  function stockBadge(available) {
    if (available <= 0) return <Badge status="OUT_OF_STOCK">{t('product.outOfStock')}</Badge>;
    if (available <= LOW_STOCK_THRESHOLD) return <Badge status="LOW_STOCK">{t('inventory.lowStock', { count: available })}</Badge>;
    return <Badge status="IN_STOCK">{t('inventory.inStockCount', { count: available })}</Badge>;
  }

  return (
    <div>
      <div className="ops-toolbar">
        <label style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontSize: 14, cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={lowStockOnly}
            onChange={(e) => {
              setPage(1);
              setLowStockOnly(e.target.checked);
            }}
          />
          {t('inventory.lowOnly', { threshold: LOW_STOCK_THRESHOLD })}
        </label>
        <button
          type="button"
          className="btn btn--secondary btn--sm"
          onClick={() => setReloadKey((k) => k + 1)}
        >
          {t('inventory.refresh')}
        </button>
      </div>

      <div className="panel table-wrap">
        {loading ? (
          <div style={{ padding: 32, textAlign: 'center' }} className="muted">
            {t('inventory.loading')}
          </div>
        ) : result?.failed ? (
          <div className="form-error" role="alert">{t('inventory.loadError')}</div>
        ) : result?.data?.length ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>{t('inventory.sku')}</th>
                <th>{t('ops.products')}</th>
                <th>{t('inventory.variant')}</th>
                <th>{t('inventory.total')}</th>
                <th>{t('inventory.reserved')}</th>
                <th>{t('inventory.available')}</th>
                <th style={{ textAlign: 'right' }}>{t('inventory.updateTotal')}</th>
              </tr>
            </thead>
            <tbody>
              {result.data.map((item) => {
                const draft = drafts[item.variantId] ?? String(item.quantity);
                const trimmed = draft.trim();
                const changed = trimmed !== '' && Number(trimmed) !== item.quantity;
                const busy = savingId === item.variantId;
                return (
                  <tr key={item.variantId}>
                    <td className="muted">#{item.variantId}</td>
                    <td style={{ fontWeight: 500 }}>{item.productName}</td>
                    <td>
                      {item.size} / {t(`color.${item.color}`, undefined, item.color)}
                    </td>
                    <td>{item.quantity}</td>
                    <td className="muted">{item.reservedQuantity}</td>
                    <td>{stockBadge(item.availableQuantity)}</td>
                    <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                      <input
                        type="number"
                        min={item.reservedQuantity}
                        className="input"
                        aria-label={t('inventory.stockForSku', { id: item.variantId })}
                        style={{ width: 88, height: 34, display: 'inline-block', marginRight: 8, padding: '0 8px' }}
                        value={draft}
                        onChange={(e) => setDrafts((d) => ({ ...d, [item.variantId]: e.target.value }))}
                      />
                      <button
                        type="button"
                        className="btn btn--sm"
                        disabled={!changed || busy}
                        onClick={() => onUpdateStock(item)}
                      >
                        {t(busy ? 'manage.saving' : 'inventory.save')}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          <EmptyState
            title={t(lowStockOnly ? 'inventory.noLowStock' : 'inventory.empty')}
            description={lowStockOnly ? t('inventory.noLowStockDetail') : undefined}
          />
        )}
      </div>

      {result && !result.failed && (
        <Pagination page={result.page} limit={result.limit} total={result.total} onPageChange={setPage} />
      )}
    </div>
  );
}