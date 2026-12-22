import { useLocale } from './CatalogLocale.jsx';

export default function LanguageSwitcher() {
  const { language, setLanguage, t } = useLocale();

  return (
    <div className="catalog-language" role="group" aria-label={t('store.language')}>
      {['vi', 'en'].map((code) => (
        <button key={code} type="button" lang={code} aria-pressed={language === code} onClick={() => setLanguage(code)}>
          {code.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
