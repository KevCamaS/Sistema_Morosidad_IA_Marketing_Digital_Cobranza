import { useMemo } from 'react';
import { useTheme } from '../context/ThemeContext';

export function useChartTheme() {
  const { isDark } = useTheme();

  return useMemo(
    () => ({
      text: isDark ? '#F1F5F9' : '#1B2838',
      muted: isDark ? '#CBD5E1' : '#64748B',
      axis: isDark ? '#94A3B8' : '#475569',
      split: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(27,40,56,0.1)',
      tooltipBg: isDark ? '#243447' : '#FFFFFF',
      tooltipBorder: isDark ? '#475569' : '#E2E8F0',
      chartHeight: 400,
    }),
    [isDark],
  );
}

export function truncateLabel(text, max = 24) {
  if (!text) return '—';
  return text.length > max ? `${text.slice(0, max - 1)}…` : text;
}
