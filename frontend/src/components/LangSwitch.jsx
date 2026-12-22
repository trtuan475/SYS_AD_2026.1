import { useI18n } from '../i18n/I18nContext.jsx';

export default function LangSwitch() {
  const { lang, toggleLang, t } = useI18n();
  return (
    <button
      type="button"
      className="btn btn--secondary btn--sm"
      data-testid="lang-switch"
      aria-label={t('common.switchLang')}
      onClick={toggleLang}
      style={{ minWidth: 48, padding: '0 10px' }}
    >
      {lang === 'vi' ? 'VI' : 'EN'}
    </button>
  );
}