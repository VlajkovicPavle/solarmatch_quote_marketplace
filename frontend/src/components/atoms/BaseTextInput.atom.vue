<script setup lang="ts">
const model = defineModel<string>({ required: true })
</script>

<template>
  <input v-model="model" class="text-input" />
</template>

<style scoped>
.text-input {
  padding: var(--sm-s2);
  border: var(--sm-border-width) solid var(--sm-field-line);
  border-radius: var(--sm-radius);
  background: var(--sm-surface);
  color: var(--sm-text);
}
</style>
