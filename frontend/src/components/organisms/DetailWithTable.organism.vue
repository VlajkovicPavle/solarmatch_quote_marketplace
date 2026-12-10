<script setup lang="ts">
import { useId, type VNode } from 'vue'

defineProps<{ tableTitle: string }>()
defineSlots<{
  detail(): VNode[]
  table(): VNode[]
}>()
const headingId = useId()
</script>

<template>
  <div class="detail-with-table">
    <slot name="detail" />
    <section :aria-labelledby="headingId">
      <h2 :id="headingId">{{ tableTitle }}</h2>
      <div class="table-viewport"><slot name="table" /></div>
    </section>
  </div>
</template>

<style scoped>
.detail-with-table {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--sm-s6);
}
h2 {
  margin: 0 0 var(--sm-s3);
}
.table-viewport {
  overflow-x: auto;
}
</style>
