<script setup lang="ts">
import LoadingSpinner from './LoadingSpinner.atom.vue'

const {
  type = 'button',
  variant = 'primary',
  disabled,
  loading,
} = defineProps<{
  type?: 'button' | 'submit' | 'reset'
  variant?: 'primary' | 'icon'
  disabled?: boolean
  loading?: boolean
}>()
</script>

<template>
  <button
    class="base-button"
    :class="variant"
    :type="type"
    :disabled="disabled || loading"
    :aria-busy="loading"
  >
    <LoadingSpinner
      v-if="loading"
      :defer-ms="0"
      :show-label="false"
      aria-hidden="true"
    />
    <slot v-if="!loading || variant !== 'icon'" />
  </button>
</template>

<style scoped>
.base-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--sm-s2);
  padding: var(--sm-s2);
  border: 0;
  border-radius: var(--sm-radius);
  background: var(--sm-action);
  color: var(--sm-on-action);
  cursor: pointer;
}
.icon {
  padding: 0;
  background: transparent;
  color: inherit;
}
.icon:hover:not(:disabled) {
  background: var(--sm-subtle);
}
.icon:focus-visible {
  outline-offset: calc(-1 * var(--sm-focus-width));
}
.base-button:disabled {
  background: var(--sm-subtle);
  color: var(--sm-muted);
  cursor: default;
}
</style>
