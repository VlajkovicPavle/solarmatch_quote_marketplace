<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { InstallerProjectDto } from '../../../projects/dto/project-list-response.dto'
import {
  installerFields,
  projectDetailRows,
} from '../../../projects/project-display-fields'
import BaseDetail from '../BaseDetail.organism.vue'

const props = defineProps<{ project: InstallerProjectDto }>()
const { t } = useI18n()
const rows = computed(() =>
  projectDetailRows(props.project, installerFields, t),
)
</script>

<template>
  <BaseDetail :title="t('projects.detailFields')" :rows="rows" />
</template>
