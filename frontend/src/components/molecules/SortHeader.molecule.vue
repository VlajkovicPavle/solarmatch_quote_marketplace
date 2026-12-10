<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { SortDirection } from '../../collections/model/table-column.model'
import BaseButton from '../atoms/BaseButton.atom.vue'

defineProps<{ label: string; direction?: SortDirection }>()
const emit = defineEmits<{ select: [] }>()
const { t } = useI18n()
</script>

<template>
  <BaseButton
    class="sort-header"
    variant="icon"
    :aria-label="t('collection.sortBy', { label })"
    :title="t('collection.sortBy', { label })"
    @click="emit('select')"
  >
    {{ label }}
    <span v-if="direction === SortDirection.Ascending" aria-hidden="true"
      >↑</span
    >
    <span v-else-if="direction === SortDirection.Descending" aria-hidden="true"
      >↓</span
    >
    <span v-else aria-hidden="true">↕</span>
  </BaseButton>
</template>

<style scoped>
.sort-header {
  font-weight: inherit;
}
</style>
