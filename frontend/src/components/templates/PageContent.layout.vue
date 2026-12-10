<script setup lang="ts">
import PageIntro from '../organisms/PageIntro.organism.vue'

defineOptions({ name: 'PageContentLayout' })
defineProps<{ title: string; subtitle?: string; illustrated?: boolean }>()
</script>

<template>
  <article>
    <PageIntro
      class="intro"
      :title="title"
      :subtitle="subtitle"
      :illustrated="illustrated"
    >
      <template #action><slot name="action" /></template>
      <template #toolbar><slot name="toolbar" /></template>
      <template v-if="$slots.intro" #intro><slot name="intro" /></template>
    </PageIntro>
    <slot />
  </article>
</template>

<style scoped>
.intro:not(:last-child) {
  margin-block-end: var(--sm-s4);
}
</style>
