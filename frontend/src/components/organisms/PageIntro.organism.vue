<script setup lang="ts">
defineProps<{ title: string; subtitle?: string; illustrated?: boolean }>()
</script>

<template>
  <header class="page-intro">
    <div class="heading">
      <div class="title-row">
        <h1>{{ title }}</h1>
        <slot name="toolbar" />
        <slot name="action" />
      </div>
      <slot name="intro">
        <p v-if="subtitle">{{ subtitle }}</p>
      </slot>
    </div>
    <span v-if="illustrated" class="solar-array" aria-hidden="true"></span>
  </header>
</template>

<style scoped>
.page-intro {
  display: flex;
  align-items: flex-start;
  gap: var(--sm-s5);
  container-type: inline-size;
}
.heading {
  flex: 1 1 0;
  min-inline-size: 0;
  overflow-wrap: anywhere;
}
.title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sm-s2) var(--sm-s4);
}
.title-row:not(:last-child) {
  margin-block-end: var(--sm-s3);
}
h1 {
  align-self: flex-start;
  margin: 0;
  font-size: var(--sm-font-title);
  line-height: var(--sm-leading-title);
  font-weight: 300;
}
.heading p,
.heading :slotted(p) {
  max-inline-size: 60ch;
  margin: 0;
  color: var(--sm-muted);
}
.solar-array {
  display: none;
}
@container (min-width: 40rem) {
  .solar-array {
    display: block;
    flex: 0 1 32%;
    max-inline-size: 22rem;
    aspect-ratio: 640 / 248;
    background-color: var(--sm-line);
    mask: url('../../assets/solar-array.svg') center / contain no-repeat;
  }
}
</style>
