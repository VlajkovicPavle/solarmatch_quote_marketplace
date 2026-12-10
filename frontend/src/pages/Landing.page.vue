<script setup lang="ts">
import { useI18n } from 'vue-i18n'

defineOptions({ name: 'LandingPage' })

const { t } = useI18n()
</script>

<template>
  <article>
    <h1>{{ t('landing.title') }}</h1>
    <p class="intro">{{ t('landing.intro') }}</p>
  </article>
</template>

<style scoped>
article {
  padding-block: var(--sm-s7);
}
h1 {
  margin: 0;
  font-size: var(--sm-font-title);
  line-height: var(--sm-leading-title);
  font-weight: 300;
}
.intro {
  max-width: 60ch;
  margin-block: var(--sm-s3) 0;
  color: var(--sm-muted);
}
</style>
