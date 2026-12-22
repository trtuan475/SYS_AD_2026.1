import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api } from '../../api/client.js';
import Badge from '../../components/ui/Badge.jsx';
import EmptyState from '../../components/ui/EmptyState.jsx';
import Pagination from '../../components/ui/Pagination.jsx';
import { useI18n } from '../../i18n/I18nContext.jsx';
import '../catalog.css';

const LOW_STOCK_THRESHOLD = 5;

export default function InventoryManagementPage() {
  const { t } = useI18n();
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
        toast.error(err.message || t('manageInventory.errLoad'));
        setResult({ key: fetchKey, data: [], page, limit: 20, total: 0 });
      });

    return () => controller.abort();
  }, [fetchKey, lowStockOnly, page, t]);

  const loading = result?.key !== fetchKey;

  async function onUpdateStock(item) {
    const raw = (drafts[item.variantId] ?? '').trim();
    if (raw === '') {
      toast.error(t('manageInventory.errEmpty'));
      return;
    }
    const qty = Number(raw);
    if (!Number.isInteger(qty) || qty < 0) {
      toast.error(t('manageInventory.errInvalid'));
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
      toast.success(t('manageInventory.updated', { id: item.variantId }));
    } catch (err) {
      toast.error(err.message || t('manageInventory.errUpdate'));
    } finally {
      setSavingId(null);
    }
  }

  function stockBadge(available) {
    if (available <= 0) return <Badge status="OUT_OF_STOCK">{t('common.outOfStock')}</Badge>;
    if (available <= LOW_STOCK_THRESHOLD) {
      return <Badge status="LOW_STOCK">{t('manageInventory.lowStock', { count: available })}</Badge>;
    }
    return <Badge status="IN_STOCK">{t('manageInventory.availableCount', { count: available })}</Badge>;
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
          {t('manageInventory.lowStockFilter', { threshold: LOW_STOCK_THRESHOLD })}
        </label>
        <button
          type="button"
          className="btn btn--secondary btn--sm"
          onClick={() => setReloadKey((k) => k + 1)}
        >
          {t('common.refresh')}
        </button>
      </div>

      <div className="panel table-wrap">
        {loading ? (
          <div style={{ padding: 32, textAlign: 'center' }} className="muted">
            {t('manageInventory.loading')}
          </div>
        ) : result?.data?.length ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>SKU</th>
                <th>{t('manageInventory.colProduct')}</th>
                <th>{t('manageInventory.colVariant')}</th>
                <th>{t('manageInventory.colTotal')}</th>
                <th>{t('manageInventory.colReserved')}</th>
                <th>{t('manageInventory.colAvailable')}</th>
                <th style={{ textAlign: 'right' }}>{t('manageInventory.colUpdate')}</th>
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
                      {item.size} / {item.color}
                    </td>
                    <td>{item.quantity}</td>
                    <td className="muted">{item.reservedQuantity}</td>
                    <td>{stockBadge(item.availableQuantity)}</td>
                    <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                      <input
                        type="number"
                        min={item.reservedQuantity}
                        className="input"
                        aria-label={t('manageInventory.stockAria', { id: item.variantId })}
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
                        {busy ? '…' : t('common.save')}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          <EmptyState title={t('manageInventory.emptyTitle')} description={t('manageInventory.emptyDesc')} />
        )}
      </div>

      {result && (
        <Pagination page={result.page} limit={result.limit} total={result.total} onPageChange={setPage} />
      )}
    </div>
  );
}
