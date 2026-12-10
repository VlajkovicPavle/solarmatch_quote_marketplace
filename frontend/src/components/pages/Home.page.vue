<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import MarketplaceGuide from '../organisms/home/MarketplaceGuide.organism.vue'
import PageContentLayout from '../templates/PageContent.layout.vue'

defineOptions({ name: 'HomePage' })

const { t } = useI18n()
</script>

<template>
  <PageContentLayout :title="t('landing.title')">
    <MarketplaceGuide />
  </PageContentLayout>
</template>
