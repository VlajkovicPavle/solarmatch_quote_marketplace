<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { InstallerProjectDetailDto } from '../../../projects/dto/project-detail.dto'
import {
  installerDetailFields,
  projectDetailRows,
} from '../../../projects/project-display-fields'
import BaseDetail from '../BaseDetail.organism.vue'

const props = defineProps<{ project: InstallerProjectDetailDto }>()
const { t } = useI18n()
const rows = computed(() =>
  projectDetailRows(props.project, installerDetailFields, t),
)
</script>

<template>
  <BaseDetail :title="t('projects.detailFields')" :rows="rows" />
</template>
