<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { useStatePicker } from '../../../locations/use-state-picker'
import BaseAutoselect from '../../atoms/BaseAutoselect.atom.vue'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import PaginationControls from '../PaginationControls.molecule.vue'

const selection = defineModel<{ value: string; label: string }>()
defineProps<{
  picker: ReturnType<typeof useStatePicker>
  placeholder: string
}>()
const { t } = useI18n()
</script>

<template>
  <BaseAutoselect
    v-model="selection"
    :open="picker.open"
    :placeholder="placeholder"
    :search-label="t('projects.searchStates')"
    :options="picker.options"
    :busy="picker.busy"
    :failed="picker.failed"
    @update:open="picker.setOpen"
    @search="picker.search"
  >
    <template #actions>
      <BaseButton
        v-if="picker.showRetry"
        :loading="picker.fetching"
        @click="picker.retry"
        >{{ t('collection.retry') }}</BaseButton
      >
      <PaginationControls
        v-else-if="picker.pagination"
        :page="picker.pagination.page"
        :next-page="picker.pagination.nextPage"
        @change="picker.setPage"
      />
    </template>
  </BaseAutoselect>
</template>
