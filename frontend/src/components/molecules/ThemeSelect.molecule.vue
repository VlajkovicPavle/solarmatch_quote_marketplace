<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { THEMES } from '../../theme/model/theme.model'
import { selectTheme, theme } from '../../theme/theme.service'
import BaseIcon from '../atoms/BaseIcon.atom.vue'
import BaseSelect from '../atoms/BaseSelect.atom.vue'

const { t } = useI18n()
const themeOptions = computed(() =>
  THEMES.map((value) => ({ value, label: t(`theme.${value}`) })),
)
</script>

<template>
  <label class="theme">
    <BaseIcon name="theme" />
    <span>{{ t('theme.label') }}</span>
    <BaseSelect
      :model-value="theme"
      class="theme-select"
      name="theme"
      :options="themeOptions"
      @update:model-value="selectTheme"
    />
  </label>
</template>

<style scoped>
.theme {
  display: inline-flex;
  align-items: center;
  gap: var(--sm-s2);
  color: var(--sm-muted);
  font-size: 0.875rem;
}
.theme > .theme-select {
  min-block-size: 2.75rem;
  padding-block: 0;
  border: 0;
  border-bottom: var(--sm-border-width) solid var(--sm-field-line);
}
</style>
