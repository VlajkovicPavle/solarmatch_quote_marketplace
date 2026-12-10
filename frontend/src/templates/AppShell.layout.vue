<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import BaseIcon from '../components/atoms/BaseIcon.atom.vue'
import ThemeSelect from '../components/molecules/ThemeSelect.molecule.vue'
import NavigationSidebar from '../components/organisms/NavigationSidebar.organism.vue'
import { ToastType } from '../notifications/model/toast-type.model'
import { showToast } from '../notifications/toast.service'
import type { Theme } from '../theme/model/theme.model'
import { selectTheme, theme } from '../theme/theme.service'

defineOptions({ name: 'AppShellLayout' })

const { t } = useI18n()

function changeTheme(value: Theme) {
  selectTheme(value)
  const message = t('theme.changed', { theme: t(`theme.${value}`) })
  showToast(ToastType.Success, message)
}
</script>

<template>
  <div class="shell">
    <header>
      <div class="container masthead">
        <span class="wordmark">
          <BaseIcon class="brand-icon" name="solar" />
          {{ t('brand') }}
        </span>
        <ThemeSelect :model-value="theme" @update:model-value="changeTheme" />
      </div>
    </header>
    <div class="workspace">
      <NavigationSidebar />
      <main class="container"><slot /></main>
    </div>
  </div>
</template>

<style scoped>
.shell {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  grid-template-rows: auto 1fr;
  min-block-size: 100dvh;
}
.workspace {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
}
header {
  border-bottom: var(--sm-border-width) solid var(--sm-shell-line);
}
.container {
  padding-inline: var(--sm-shell-gutter, var(--sm-s3));
}
main {
  overflow-wrap: anywhere;
}
.masthead {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--sm-s2);
  min-height: var(--sm-s7);
}
.wordmark {
  display: inline-flex;
  align-items: center;
  gap: var(--sm-s2);
  font-weight: 600;
  font-size: 1.125rem;
}
.wordmark > .brand-icon {
  --size-base-icon-local: 1.5rem;
}
</style>
