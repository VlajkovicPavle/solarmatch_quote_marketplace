<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { Role } from '../../auth/model/role.model'
import { RouteName } from '../../router/model/route-name.model'
import BaseButton from '../atoms/BaseButton.atom.vue'
import BaseIcon from '../atoms/BaseIcon.atom.vue'

const STORAGE_KEY = 'solarmatch.sidebar.expanded'

defineProps<{ role: Role }>()
const { t } = useI18n()
const expanded = ref(readExpanded())

function readExpanded(): boolean {
  try {
    const saved = sessionStorage.getItem(STORAGE_KEY)
    if (saved === 'true' || saved === 'false') return saved === 'true'
  } catch {
    // Use the screen width when the browser blocks session storage.
  }
  return !window.matchMedia('(max-width: 40rem)').matches
}

function toggleSidebar() {
  expanded.value = !expanded.value
  try {
    sessionStorage.setItem(STORAGE_KEY, String(expanded.value))
  } catch {
    // Keep the choice for this page when the browser blocks session storage.
  }
}
</script>

<template>
  <aside class="sidebar" :class="{ compact: !expanded }">
    <div class="sidebar-header">
      <span v-if="expanded">{{ t('navigation.title') }}</span>
      <BaseButton
        class="sidebar-toggle"
        variant="icon"
        aria-controls="primary-navigation"
        :aria-expanded="expanded"
        :aria-label="t(expanded ? 'navigation.collapse' : 'navigation.expand')"
        :title="t(expanded ? 'navigation.collapse' : 'navigation.expand')"
        @click="toggleSidebar"
      >
        <BaseIcon :name="expanded ? 'panelClose' : 'panelOpen'" />
      </BaseButton>
    </div>
    <nav id="primary-navigation" :aria-label="t('navigation.title')">
      <RouterLink
        class="nav-link"
        :to="{ name: RouteName.Home }"
        :aria-label="t('navigation.home')"
        :title="expanded ? undefined : t('navigation.home')"
      >
        <BaseIcon name="home" />
        <span v-if="expanded">{{ t('navigation.home') }}</span>
      </RouterLink>
      <RouterLink
        v-if="role === Role.Homeowner"
        class="nav-link"
        :to="{ name: RouteName.Projects }"
        :aria-label="t('projects.title')"
        :title="expanded ? undefined : t('projects.title')"
      >
        <BaseIcon name="solar" />
        <span v-if="expanded">{{ t('projects.title') }}</span>
      </RouterLink>
    </nav>
  </aside>
</template>

<style scoped>
.sidebar {
  inline-size: min(var(--sm-sidebar-width, 13rem), 42vw);
  background: var(--sm-surface);
  color: var(--sm-text);
  border-inline-end: var(--sm-border-width) solid var(--sm-shell-line);
  font-size: var(--sm-font-label);
}
.sidebar.compact {
  inline-size: var(--sm-s7);
}
.sidebar-header,
.nav-link {
  display: flex;
  align-items: center;
  min-block-size: var(--sm-s7);
}
.sidebar-header {
  padding-inline-start: var(--sm-s3);
  justify-content: space-between;
  color: var(--sm-muted);
}
.sidebar-toggle {
  flex: none;
  inline-size: calc(var(--sm-s7) - var(--sm-s1));
  min-block-size: var(--sm-s7);
}
.nav-link {
  gap: var(--sm-s3);
  padding-inline: var(--sm-s3);
  border-inline-start: var(--sm-focus-width) solid transparent;
  color: inherit;
  text-decoration: none;
}
.nav-link[aria-current='page'] {
  border-color: var(--sm-selected-line);
  background: var(--sm-subtle);
  font-weight: 600;
}
.compact .sidebar-header,
.compact .nav-link {
  justify-content: center;
  padding-inline: 0;
}
.nav-link:hover {
  background: var(--sm-subtle);
}
.nav-link:focus-visible {
  outline-offset: calc(-1 * var(--sm-focus-width));
}
</style>
