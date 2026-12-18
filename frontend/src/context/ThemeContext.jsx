import { createContext, useContext, useEffect, useState } from 'react';

const ThemeContext = createContext({ dark: true, toggle: () => {} });

// Aplica el tema en <html> de inmediato. Tiene que ocurrir ANTES de que
// React vuelva a dibujar: los gráficos leen los colores de los tokens CSS
// mientras se dibujan (useChartColors) y, si la clase cambiara después,
// quedarían con los colores del tema anterior.
const aplicarTema = (dark) => {
  document.documentElement.classList.toggle('dark', dark);
};

export function ThemeProvider({ children }) {
  // Default a 'dark' si no hay valor en localStorage
  const [dark, setDark] = useState(() => {
    const stored = localStorage.getItem('theme');
    const inicial = stored === null ? true : stored === 'dark';
    aplicarTema(inicial);
    return inicial;
  });

  // Persistir la preferencia (no afecta al dibujo, puede ir después).
  useEffect(() => {
    localStorage.setItem('theme', dark ? 'dark' : 'light');
  }, [dark]);

  const toggle = () => {
    const nuevo = !dark;
    aplicarTema(nuevo);
    setDark(nuevo);
  };

  return (
    <ThemeContext.Provider value={{ dark, toggle }}>
      {children}
    </ThemeContext.Provider>
  );
}

export const useThemeContext = () => useContext(ThemeContext);
