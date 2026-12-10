<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import {
  useProjectDraftForm,
  type ProjectField,
} from '../../../projects/form/use-project-draft-form'
import ProjectFieldEditor from '../../molecules/projects/ProjectFieldEditor.molecule.vue'

const { t } = useI18n()
const props = defineProps<{ accountId: number }>()
const emit = defineEmits<{ saved: [] }>()
const form = useProjectDraftForm(props.accountId, () => emit('saved'))
const { pending, submit } = form
defineExpose({ pending })
const fields: ProjectField[] = [
  'address',
  'zip',
  'state',
  'bill',
  'roof',
  'note',
]
</script>

<template>
  <form class="draft-form" novalidate :inert="pending" @submit.prevent="submit">
    <div v-for="field in fields" :key="field" class="field">
      <label :for="`project-${field}`">{{
        t(field === 'bill' ? 'projects.averageBill' : `projects.${field}`)
      }}</label>
      <ProjectFieldEditor
        :field="field"
        :form="form"
        :input-id="`project-${field}`"
        :feedback-id="`project-${field}-error`"
      />
    </div>
  </form>
</template>

<style scoped>
.draft-form {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  gap: var(--sm-s3) var(--sm-s4);
}
.field {
  display: grid;
  gap: var(--sm-s1);
  align-content: start;
  min-inline-size: 0;
}
</style>
