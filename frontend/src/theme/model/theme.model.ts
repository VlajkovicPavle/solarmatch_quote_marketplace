export const DEFAULT_THEME = 'system'
export const THEMES = [DEFAULT_THEME, 'light', 'dark'] as const
export type Theme = (typeof THEMES)[number]
