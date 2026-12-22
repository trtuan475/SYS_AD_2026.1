import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { api, fieldErrorsFrom } from '../../api/client.js';
import Icon from '../../components/Icon.jsx';
import Badge from '../../components/ui/Badge.jsx';
import EmptyState from '../../components/ui/EmptyState.jsx';
import Modal from '../../components/ui/Modal.jsx';
import Pagination from '../../components/ui/Pagination.jsx';
import TextField from '../../components/ui/TextField.jsx';
import { useLocale } from '../../locales/CatalogLocale.jsx';
import { formatVND } from '../../utils/format.js';
import '../catalog.css';

const EMPTY_VARIANT = { size: 'M', color: 'Đen', price: '', initialStock: '10', existing: false };

function toFormState(product, defaultCatId) {
  if (!product) {
    return {
      categoryId: String(defaultCatId || ''),
      name: '',
      description: '',
      basePrice: '',
      status: 'ACTIVE',
      images: [],
      variants: [{ ...EMPTY_VARIANT }],
    };
  }
  return {
    categoryId: String(product.categoryId),
    name: product.name ?? '',
    description: product.description ?? '',
    basePrice: String(product.basePrice ?? ''),
    status: product.status ?? 'ACTIVE',
    images: product.images ?? [],
    variants: (product.variants ?? []).map((v) => ({
      size: v.size,
      color: v.color,
      price: String(v.price),
      initialStock: String(v.quantity ?? 0),
      existing: true,
    })),
  };
}

export default function ProductManagementPage() {
  const { language, t } = useLocale();
  const [categories, setCategories] = useState([]);
  const [q, setQ] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);
  const [result, setResult] = useState(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(toFormState(null, ''));
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    api('/categories')
      .then((res) => setCategories(res.data ?? []))
      .catch(() => setCategories([]));
  }, []);

  const fetchKey = `${q}|${page}|${reloadKey}`;

  useEffect(() => {
    const controller = new AbortController();
    const qs = new URLSearchParams({ includeInactive: 'true', page: String(page), limit: '15' });
    if (q) qs.set('q', q);

    api(`/products?${qs}`, { signal: controller.signal })
      .then((res) => setResult({ key: fetchKey, ...res }))
      .catch((err) => {
        if (err.name === 'AbortError') return;
        setResult({ key: fetchKey, failed: true });
      });

    return () => controller.abort();
  }, [fetchKey, q, page]);

  const loading = result?.key !== fetchKey;

  function openCreate() {
    setEditingId(null);
    setForm(toFormState(null, categories[0]?.categoryId ?? ''));
    setErrors({});
    setFormError(null);
    setModalOpen(true);
  }

  async function openEdit(productId) {
    try {
      const detail = await api(`/products/${productId}`);
      setEditingId(productId);
      setForm(toFormState(detail, categories[0]?.categoryId ?? ''));
      setErrors({});
      setFormError(null);
      setModalOpen(true);
    } catch (err) {
      toast.error((language === 'vi' && err.message) || t('manage.detailsError'));
    }
  }

  async function onDeactivate(product) {
    if (product.status === 'INACTIVE') return;
    try {
      await api(`/products/${product.productId}/deactivate`, { method: 'PATCH' });
      toast.success(t('manage.hidden', { name: product.name }));
      setReloadKey((k) => k + 1);
    } catch (err) {
      toast.error((language === 'vi' && err.message) || t('manage.hideError'));
    }
  }

  async function onUploadImage(e) {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('image', file);
      const { url } = await api('/products/upload-image', { method: 'POST', body: fd });
      setForm((f) => ({ ...f, images: [...f.images, url] }));
      toast.success(t('manage.uploaded'));
    } catch (err) {
      toast.error((language === 'vi' && err.message) || t('manage.uploadError'));
    } finally {
      setUploading(false);
    }
  }

  function updateVariant(idx, field, value) {
    setForm((f) => ({
      ...f,
      variants: f.variants.map((v, i) => (i === idx ? { ...v, [field]: value } : v)),
    }));
  }

  function addVariantRow() {
    setForm((f) => ({
      ...f,
      variants: [...f.variants, { size: '', color: '', price: f.basePrice || '', initialStock: '0', existing: false }],
    }));
  }

  function removeVariantRow(idx) {
    setForm((f) => ({
      ...f,
      variants:
        f.variants.length > 1 && !f.variants[idx]?.existing
          ? f.variants.filter((_, i) => i !== idx)
          : f.variants,
    }));
  }

  async function onSubmit(e) {
    e.preventDefault();
    if (saving) return;

    const nextErr = {};
    if (form.name.trim().length < 3) nextErr.name = t('manage.nameError');
    if (!form.categoryId) nextErr.categoryId = t('manage.categoryError');
    if (!Number(form.basePrice) || Number(form.basePrice) <= 0) nextErr.basePrice = t('manage.priceError');

    const seen = new Set();
    for (const v of form.variants) {
      if (!v.size.trim() || !v.color.trim() || Number(v.price) <= 0 || Number(v.initialStock) < 0) {
        nextErr.variants = t('manage.variantError');
        break;
      }
      const key = `${v.size.trim().toLowerCase()}|${v.color.trim().toLowerCase()}`;
      if (seen.has(key)) {
        nextErr.variants = t('manage.duplicateVariant', { size: v.size, color: v.color });
        break;
      }
      seen.add(key);
    }

    setErrors(nextErr);
    setFormError(null);
    if (Object.keys(nextErr).length) return;

    const body = {
      categoryId: Number(form.categoryId),
      name: form.name.trim(),
      description: form.description.trim() || null,
      basePrice: Number(form.basePrice),
      images: form.images,
      status: form.status,
      variants: form.variants.map((v) => ({
        size: v.size.trim(),
        color: v.color.trim(),
        price: Number(v.price),
        initialStock: Number(v.initialStock) || 0,
      })),
    };

    setSaving(true);
    try {
      if (editingId) {
        await api(`/products/${editingId}`, { method: 'PUT', body });
        toast.success(t('manage.updated'));
      } else {
        await api('/products', { method: 'POST', body });
        toast.success(t('manage.created'));
      }
      setModalOpen(false);
      setReloadKey((k) => k + 1);
    } catch (err) {
      if (err.status === 400) {
        const fields = fieldErrorsFrom(err);
        setErrors(
          language === 'vi'
            ? fields
            : Object.fromEntries(Object.keys(fields).map((field) => [field, t('manage.invalidField')])),
        );
      }
      setFormError((language === 'vi' && err.message) || t('manage.saveError'));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div>
      <div className="ops-toolbar">
        <form
          style={{ display: 'flex', gap: 8, flex: '1 1 280px', maxWidth: 420 }}
          onSubmit={(e) => {
            e.preventDefault();
            setPage(1);
            setQ(searchInput.trim());
          }}
        >
          <input
            type="search"
            className="input"
            style={{ height: 38 }}
            placeholder={t('manage.searchHint')}
            aria-label={t('store.search')}
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
          />
          <button type="submit" className="btn btn--secondary btn--sm" style={{ height: 38 }}>
            <Icon name="search" size={15} /> {t('manage.search')}
          </button>
        </form>
        <button type="button" className="btn btn--sm" style={{ height: 38 }} onClick={openCreate}>
          + {t('manage.add')}
        </button>
      </div>

      <div className="panel table-wrap">
        {loading ? (
          <div style={{ padding: 32, textAlign: 'center' }} className="muted">
            {t('manage.loading')}
          </div>
        ) : result?.failed ? (
          <div className="form-error" role="alert">{t('catalog.loadError')}</div>
        ) : result?.data?.length ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>{t('manage.id')}</th>
                <th>{t('ops.products')}</th>
                <th>{t('catalog.categories')}</th>
                <th>{t('manage.price')}</th>
                <th>{t('manage.status')}</th>
                <th>{t('ops.inventory')}</th>
                <th style={{ textAlign: 'right' }}>{t('manage.actions')}</th>
              </tr>
            </thead>
            <tbody>
              {result.data.map((p) => (
                <tr key={p.productId}>
                  <td className="muted">#{p.productId}</td>
                  <td style={{ fontWeight: 500 }}>{p.name}</td>
                  <td>{p.categoryName}</td>
                  <td>{formatVND(p.basePrice)}</td>
                  <td>
                    <Badge status={p.status}>{t(p.status === 'ACTIVE' ? 'manage.active' : 'manage.inactive')}</Badge>
                  </td>
                  <td>
                    <Badge status={p.inStock ? 'IN_STOCK' : 'OUT_OF_STOCK'}>
                      {t(p.inStock ? 'manage.inStock' : 'product.outOfStock')}
                    </Badge>
                  </td>
                  <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                    <button
                      type="button"
                      className="btn btn--secondary btn--sm"
                      style={{ marginRight: 8 }}
                      onClick={() => openEdit(p.productId)}
                    >
                      {t('manage.edit')}
                    </button>
                    {p.status === 'ACTIVE' && (
                      <button
                        type="button"
                        className="btn btn--secondary btn--sm"
                        style={{ color: 'var(--color-danger)', borderColor: 'var(--color-danger)' }}
                        onClick={() => onDeactivate(p)}
                      >
                        {t('manage.hide')}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <EmptyState title={t('manage.empty')} description={t('manage.emptyHint')} />
        )}
      </div>

      {result && !result.failed && (
        <Pagination page={result.page} limit={result.limit} total={result.total} onPageChange={setPage} />
      )}

      {modalOpen && (
        <Modal
          title={editingId ? t('manage.editTitle', { id: editingId }) : t('manage.createTitle')}
          wide
          onClose={() => !saving && setModalOpen(false)}
        >
          <form noValidate onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: 14 }}>
              <TextField
                label={t('manage.name')}
                required
                value={form.name}
                onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                error={errors.name}
              />
              <div className="field">
                <label className="field__label" htmlFor="prod-cat">
                  {t('catalog.categories')} <span className="field__req">*</span>
                </label>
                <select
                  id="prod-cat"
                  className="input"
                  value={form.categoryId}
                  onChange={(e) => setForm((f) => ({ ...f, categoryId: e.target.value }))}
                >
                  {categories.map((c) => (
                    <option key={c.categoryId} value={c.categoryId}>
                      {c.name}
                    </option>
                  ))}
                </select>
                {errors.categoryId && <span className="hint hint--error">{errors.categoryId}</span>}
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
              <TextField
                label={t('manage.priceVnd')}
                type="number"
                min={1}
                required
                value={form.basePrice}
                onChange={(e) => setForm((f) => ({ ...f, basePrice: e.target.value }))}
                error={errors.basePrice}
              />
              <div className="field">
                <label className="field__label" htmlFor="prod-status">
                  {t('manage.status')}
                </label>
                <select
                  id="prod-status"
                  className="input"
                  value={form.status}
                  onChange={(e) => setForm((f) => ({ ...f, status: e.target.value }))}
                >
                  <option value="ACTIVE">{t('manage.active')}</option>
                  <option value="INACTIVE">{t('manage.inactive')}</option>
                </select>
              </div>
            </div>

            <TextField
              label={t('manage.description')}
              multiline
              value={form.description}
              onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
            />

            <div className="field">
              <span className="field__label">{t('manage.images')}</span>
              <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
                {form.images.map((url, idx) => (
                  <div key={url} style={{ position: 'relative', width: 64, height: 80 }}>
                    <img
                      src={url}
                      alt=""
                      style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: 4 }}
                    />
                    <button
                      type="button"
                      className="icon-btn"
                      aria-label={t('manage.removeImage')}
                      style={{
                        position: 'absolute',
                        top: -6,
                        right: -6,
                        width: 22,
                        height: 22,
                        background: 'var(--color-surface)',
                        border: '1px solid var(--color-line-strong)',
                      }}
                      onClick={() => setForm((f) => ({ ...f, images: f.images.filter((_, i) => i !== idx) }))}
                    >
                      <Icon name="x" size={12} />
                    </button>
                  </div>
                ))}
                <label className="btn btn--secondary btn--sm" style={{ cursor: 'pointer' }}>
                  <Icon name="upload" size={14} /> {t(uploading ? 'manage.uploading' : 'manage.upload')}
                  <input
                    type="file"
                    accept=".jpg,.jpeg,.png,.webp"
                    hidden
                    disabled={uploading}
                    onChange={onUploadImage}
                  />
                </label>
              </div>
            </div>

            <div className="field">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span className="field__label">
                  {t('manage.variants')} <span className="field__req">*</span>
                </span>
                <button type="button" className="btn btn--secondary btn--sm" onClick={addVariantRow}>
                  + {t('manage.addVariant')}
                </button>
              </div>
              {form.variants.map((v, idx) => (
                <div key={idx} className="variant-row">
                  <input
                    className="input"
                    style={{ height: 36 }}
                    placeholder={t('manage.variantSize')}
                    aria-label={t('manage.variantField', { field: t('catalog.size'), index: idx + 1 })}
                    value={v.size}
                    readOnly={v.existing}
                    disabled={v.existing}
                    onChange={(e) => updateVariant(idx, 'size', e.target.value)}
                  />
                  <input
                    className="input"
                    style={{ height: 36 }}
                    placeholder={t('catalog.color')}
                    aria-label={t('manage.variantField', { field: t('catalog.color'), index: idx + 1 })}
                    value={v.color}
                    readOnly={v.existing}
                    disabled={v.existing}
                    onChange={(e) => updateVariant(idx, 'color', e.target.value)}
                  />
                  <input
                    type="number"
                    min={1}
                    className="input"
                    style={{ height: 36 }}
                    placeholder={t('manage.variantPrice')}
                    aria-label={t('manage.variantField', { field: t('manage.variantPrice'), index: idx + 1 })}
                    value={v.price}
                    onChange={(e) => updateVariant(idx, 'price', e.target.value)}
                  />
                  <input
                    type="number"
                    min={0}
                    className="input"
                    style={{ height: 36 }}
                    placeholder={t('manage.initialStock')}
                    aria-label={t('manage.variantField', { field: t('manage.initialStock'), index: idx + 1 })}
                    title={t(v.existing ? 'manage.stockHint' : 'manage.initialStock')}
                    value={v.initialStock}
                    readOnly={v.existing}
                    disabled={v.existing}
                    onChange={(e) => updateVariant(idx, 'initialStock', e.target.value)}
                  />
                  {!v.existing ? (
                    <button
                      type="button"
                      className="icon-btn"
                      aria-label={t('manage.removeVariant')}
                      disabled={form.variants.length <= 1}
                      onClick={() => removeVariantRow(idx)}
                    >
                      <Icon name="x" size={16} />
                    </button>
                  ) : (
                    <span style={{ width: 36 }} aria-hidden="true" />
                  )}
                </div>
              ))}
              {errors.variants && <span className="hint hint--error">{errors.variants}</span>}
            </div>

            {formError && (
              <div className="form-error" role="alert">
                {formError}
              </div>
            )}

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: 6 }}>
              <button
                type="button"
                className="btn btn--secondary"
                disabled={saving}
                onClick={() => setModalOpen(false)}
              >
                {t('account.cancel')}
              </button>
              <button type="submit" className="btn" disabled={saving}>
                {t(saving ? 'manage.saving' : editingId ? 'manage.save' : 'manage.create')}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
