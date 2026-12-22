import { createContext, useContext, useState } from 'react';
import en from './en.json';
import vi from './vi.json';

const STORAGE_KEY = 'aura-wear.language';

function translate(messages, key, values = {}, fallback = key) {
  return (messages[key] ?? vi[key] ?? fallback).replace(/\{(\w+)\}/g, (token, name) => String(values[name] ?? token));
}

const LocaleContext = createContext({ language: 'vi', t: (key, values, fallback) => translate(vi, key, values, fallback) });

export function useLocale() {
  return useContext(LocaleContext);
}

export function CatalogLocaleProvider({ enabled, children }) {
  const [preference, setPreference] = useState(() => {
    try {
      return localStorage.getItem(STORAGE_KEY) === 'en' ? 'en' : 'vi';
    } catch {
      return 'vi';
    }
  });
  const language = enabled ? preference : 'vi';

  function setLanguage(next) {
    setPreference(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // Switching still works for the current visit if storage is unavailable.
    }
  }

  return (
    <LocaleContext.Provider value={{ language, setLanguage, t: (key, values, fallback) => translate(language === 'en' ? en : vi, key, values, fallback) }}>
      {children}
    </LocaleContext.Provider>
  );
}
