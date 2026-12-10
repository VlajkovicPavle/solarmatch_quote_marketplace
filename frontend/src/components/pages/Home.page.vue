<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import PageContentLayout from '../templates/PageContent.layout.vue'

defineOptions({ name: 'HomePage' })

const { t } = useI18n()
</script>

<template>
  <PageContentLayout
    :title="t('landing.title')"
    :subtitle="t('landing.intro')"
  />
</template>
