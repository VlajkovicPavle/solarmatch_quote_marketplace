import { readonly, ref } from 'vue'
import { DEFAULT_THEME, THEMES, type Theme } from './model/theme.model'

const STORAGE_KEY = 'solarmatch.theme'

const selectedTheme = ref<Theme>(DEFAULT_THEME)
export const theme = readonly(selectedTheme)

function readTheme(): Theme {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    return THEMES.find((value) => value === saved) ?? DEFAULT_THEME
  } catch {
    return DEFAULT_THEME
  }
}

export function initializeTheme() {
  applyTheme(readTheme())
}

function applyTheme(value: Theme) {
  selectedTheme.value = value
  document.documentElement.dataset.theme = value
}

export function selectTheme(value: Theme) {
  applyTheme(value)
  try {
    localStorage.setItem(STORAGE_KEY, value)
  } catch {
    // Keep the choice for this page when the browser blocks local storage.
  }
}
