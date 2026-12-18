import { Moon, SunMedium } from 'lucide-react';
import { useTheme } from '../../hooks/useTheme';

export function ThemeToggle() {
  const { dark, toggle } = useTheme();
  return (
    <button onClick={toggle} className="px-2 py-1 rounded-md hover:bg-surface-alt" aria-label="Tema">
      {dark ? (
        <SunMedium className="w-5 h-5 text-warning" />
      ) : (
        <Moon className="w-5 h-5 text-text-secondary dark:text-text-primary" />
      )}
    </button>
  );
}
export default ThemeToggle;


