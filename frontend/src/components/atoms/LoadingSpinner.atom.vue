<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

const props = withDefaults(
  defineProps<{ deferMs?: number; showLabel?: boolean }>(),
  {
    deferMs: 200,
    showLabel: true,
  },
)
const { t } = useI18n()
const visible = ref(false)
let timer: number | undefined

onMounted(() => {
  if (props.deferMs <= 0) {
    visible.value = true
    return
  }

  timer = window.setTimeout(() => {
    visible.value = true
  }, props.deferMs)
})

onBeforeUnmount(() => window.clearTimeout(timer))
</script>

<template>
  <span class="loading-spinner" role="status">
    <span v-if="visible" class="indicator">
      <span v-if="props.showLabel">{{ t('status.loading') }}</span>
    </span>
  </span>
</template>

<style scoped>
.loading-spinner {
  color: var(--sm-text);
}
.indicator {
  display: inline-flex;
  align-items: center;
  gap: var(--sm-s2);
}
.indicator::before {
  content: '';
  inline-size: var(--sm-s4);
  block-size: var(--sm-s4);
  border: 0.125rem solid var(--sm-field-line);
  border-inline-start-color: transparent;
  border-radius: 50%;
}
@media (prefers-reduced-motion: no-preference) {
  .indicator::before {
    animation: spin 1s linear infinite;
  }
}
@keyframes spin {
  to {
    transform: rotate(1turn);
  }
}
</style>
