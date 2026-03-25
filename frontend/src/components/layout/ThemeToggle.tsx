import { useEffect, useState } from 'react';
import { Moon, SunMedium } from 'lucide-react';
import { ThemeName, getStoredTheme, toggleTheme } from '../../utils/theme';

interface ThemeToggleProps {
  compact?: boolean;
}

export default function ThemeToggle({ compact = false }: ThemeToggleProps) {
  const [theme, setTheme] = useState<ThemeName>(() => getStoredTheme());

  useEffect(() => {
    const handleThemeChange = (event: Event) => {
      const nextTheme = (event as CustomEvent<ThemeName>).detail;
      if (nextTheme === 'dark' || nextTheme === 'light') {
        setTheme(nextTheme);
      } else {
        setTheme(getStoredTheme());
      }
    };

    const handleStorage = () => {
      setTheme(getStoredTheme());
    };

    window.addEventListener('theme-change', handleThemeChange as EventListener);
    window.addEventListener('storage', handleStorage);

    return () => {
      window.removeEventListener('theme-change', handleThemeChange as EventListener);
      window.removeEventListener('storage', handleStorage);
    };
  }, []);

  const isLight = theme === 'light';

  return (
    <button
      type="button"
      onClick={() => setTheme(toggleTheme(theme))}
      className={`theme-toggle-button ${compact ? 'px-2.5 py-2' : 'px-3 py-2'} rounded-lg text-sm font-medium transition-all duration-200`}
      title={isLight ? '切换到夜间模式' : '切换到明亮模式'}
      aria-label={isLight ? '切换到夜间模式' : '切换到明亮模式'}
    >
      {isLight ? <Moon size={16} /> : <SunMedium size={16} />}
      {!compact && <span>{isLight ? '夜间' : '明亮'}</span>}
    </button>
  );
}
