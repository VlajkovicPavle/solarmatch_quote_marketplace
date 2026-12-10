<script setup lang="ts" generic="T extends string">
const model = defineModel<T>({ required: true })
defineProps<{ options: { value: T; label: string }[] }>()
</script>

<template>
  <select v-model="model" class="base-select">
    <option v-for="option in options" :key="option.value" :value="option.value">
      {{ option.label }}
    </option>
  </select>
</template>

<style scoped>
.base-select {
  padding: var(--sm-s2);
  border: var(--sm-border-width) solid var(--sm-field-line);
  border-radius: var(--sm-radius);
  background: var(--sm-surface);
  color: var(--sm-text);
}
</style>
