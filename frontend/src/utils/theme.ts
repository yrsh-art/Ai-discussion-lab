export type ThemeName = 'dark' | 'light';

const STORAGE_KEY = 'ai-research-room-theme';
const DEFAULT_THEME: ThemeName = 'dark';

function isThemeName(value: string | null): value is ThemeName {
  return value === 'dark' || value === 'light';
}

export function getStoredTheme(): ThemeName {
  if (typeof window === 'undefined') {
    return DEFAULT_THEME;
  }

  const stored = window.localStorage.getItem(STORAGE_KEY);
  return isThemeName(stored) ? stored : DEFAULT_THEME;
}

export function applyTheme(theme: ThemeName): void {
  if (typeof window === 'undefined') {
    return;
  }

  document.documentElement.setAttribute('data-theme', theme);
  window.localStorage.setItem(STORAGE_KEY, theme);
  window.dispatchEvent(new CustomEvent('theme-change', { detail: theme }));
}

export function toggleTheme(currentTheme?: ThemeName): ThemeName {
  const nextTheme = (currentTheme ?? getStoredTheme()) === 'dark' ? 'light' : 'dark';
  applyTheme(nextTheme);
  return nextTheme;
}
