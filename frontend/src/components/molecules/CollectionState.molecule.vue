<script setup lang="ts">
import type { VNode } from 'vue'
import { useI18n } from 'vue-i18n'
import { CollectionStatus } from '../../collections/model/collection-state.model'
import BaseButton from '../atoms/BaseButton.atom.vue'
import BaseIcon from '../atoms/BaseIcon.atom.vue'
import LoadingSpinner from '../atoms/LoadingSpinner.atom.vue'

defineProps<{ state: CollectionStatus; retryPending?: boolean }>()
defineSlots<{
  default?(): VNode[]
  empty?(): VNode[]
  error?(): VNode[]
}>()
const emit = defineEmits<{ retry: [] }>()
const { t } = useI18n()
const titleKeys = {
  [CollectionStatus.Loading]: 'status.loading',
  [CollectionStatus.Empty]: 'collection.empty',
  [CollectionStatus.Error]: 'collection.error',
} as const
</script>

<template>
  <slot v-if="state === CollectionStatus.Ready" />
  <div v-else class="collection-state">
    <span class="state-icon" aria-hidden="true" :title="t(titleKeys[state])">
      <LoadingSpinner
        v-if="state === CollectionStatus.Loading"
        :defer-ms="0"
        :show-label="false"
      />
      <BaseIcon
        v-else-if="state === CollectionStatus.Empty"
        name="documentBlank"
      />
      <BaseIcon v-else name="warning" />
    </span>
    <div
      class="state-message"
      :role="state === CollectionStatus.Error ? 'alert' : 'status'"
    >
      <strong>{{ t(titleKeys[state]) }}</strong>
      <slot v-if="state === CollectionStatus.Empty" name="empty" />
      <slot v-else-if="state === CollectionStatus.Error" name="error" />
    </div>
    <BaseButton
      v-if="state === CollectionStatus.Error"
      :loading="retryPending"
      @click="emit('retry')"
    >
      {{ t('collection.retry') }}
    </BaseButton>
  </div>
</template>

<style scoped>
.collection-state {
  display: grid;
  place-items: center;
  gap: var(--sm-s2);
}
.state-icon {
  display: inline-flex;
  align-items: center;
}
.state-message strong {
  display: block;
}
</style>
