<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { FIRST_PAGE } from '../../collections/pagination-defaults'
import BaseButton from '../atoms/BaseButton.atom.vue'

defineProps<{ page: number; nextPage: number | null; disabled?: boolean }>()
const emit = defineEmits<{ change: [page: number] }>()
const { t } = useI18n()
</script>

<template>
  <nav class="pagination" :aria-label="t('collection.pagination')">
    <BaseButton
      :disabled="disabled || page <= FIRST_PAGE"
      @click="emit('change', page - 1)"
    >
      {{ t('collection.previous') }}
    </BaseButton>
    <span aria-live="polite">{{ t('collection.page', { page }) }}</span>
    <BaseButton
      :disabled="disabled || nextPage === null"
      @click="nextPage !== null && emit('change', nextPage)"
    >
      {{ t('collection.next') }}
    </BaseButton>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  align-items: center;
  gap: var(--sm-s3);
}
</style>
