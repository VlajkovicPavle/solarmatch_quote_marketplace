<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { onBeforeRouteLeave, onBeforeRouteUpdate } from 'vue-router'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import type { HomeownerProjectDto } from '../../../projects/dto/project-list-response.dto'
import {
  useProjectDraftForm,
  type ProjectField,
} from '../../../projects/form/use-project-draft-form'
import { ProjectStatus } from '../../../projects/model/project-status.model'
import {
  homeownerFields,
  projectDetailRows,
} from '../../../projects/project-display-fields'
import { deleteProject } from '../../../projects/projects.service'
import { useProjectMutation } from '../../../projects/use-project-mutation'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import ConfirmDialog from '../../molecules/ConfirmDialog.molecule.vue'
import ProjectFieldEditor from '../../molecules/projects/ProjectFieldEditor.molecule.vue'
import BaseDetail from '../BaseDetail.organism.vue'

const props = defineProps<{
  project: HomeownerProjectDto
  accountId: number
  actionsTarget: string
}>()
const emit = defineEmits<{ saved: [] }>()
const { t } = useI18n()
const row = { ...props.project }
const editing = ref(false)
const editForm = useProjectDraftForm(
  props.accountId,
  () => saved(t('projects.updated')),
  row,
  editing,
)
const editableFields: {
  key: keyof HomeownerProjectDto
  field: ProjectField
}[] =
  row.status === ProjectStatus.Open
    ? [
        { key: 'street_address', field: 'address' },
        { key: 'zip_code', field: 'zip' },
        { key: 'state', field: 'state' },
        { key: 'roof_type', field: 'roof' },
        { key: 'average_monthly_electric_bill', field: 'bill' },
        { key: 'note', field: 'note' },
      ]
    : []
const {
  submit: remove,
  pending: deleting,
  conflict: deleteConflict,
} = useProjectMutation(
  props.accountId,
  (_: void, signal) => deleteProject(row.id, row.revision, signal),
  () => saved(t('projects.deleted')),
)
const pending = computed(() => deleting.value || editForm.pending.value)
const conflict = computed(() => deleteConflict.value || editForm.conflict.value)

let writeSucceeded = false

function canNavigate() {
  return !pending.value || writeSucceeded
}
onBeforeRouteLeave(canNavigate)
onBeforeRouteUpdate(canNavigate)

const rows = computed(() => projectDetailRows(row, homeownerFields, t))

function cancelEdit() {
  if (pending.value) return
  editing.value = false
  editForm.resetDraft()
}

function saved(message: string) {
  writeSucceeded = true
  showToast(ToastType.Success, message)
  emit('saved')
}
</script>

<template>
  <section
    class="project-detail"
    :aria-label="t('projects.detailTitle', { id: row.id })"
  >
    <BaseDetail
      :title="t('projects.detailFields')"
      :rows="rows"
      :actions-target="actionsTarget"
      :editing="editing"
      :pending="pending"
      :write-disabled="conflict"
      novalidate
      @edit="editing = true"
      @cancel="cancelEdit"
      @save="editForm.submit"
    >
      <template
        v-for="{ key, field } in editableFields"
        :key="key"
        #[`editor-${key}`]="{ inputId, feedbackId }"
      >
        <ProjectFieldEditor
          :field="field"
          :form="editForm"
          :input-id="inputId"
          :feedback-id="feedbackId"
        />
      </template>
      <template #view-actions>
        <ConfirmDialog
          :title="t('projects.deleteTitle', { id: row.id })"
          :description="t('projects.deleteDescription')"
          :confirm-label="t('projects.delete')"
          @confirm="remove()"
        >
          <template #trigger>
            <BaseButton :loading="deleting" :disabled="conflict">{{
              t('projects.delete')
            }}</BaseButton>
          </template>
        </ConfirmDialog>
      </template>
    </BaseDetail>
    <p v-if="conflict" role="status">{{ t('projects.conflict') }}</p>
  </section>
</template>

<style scoped>
.project-detail {
  display: grid;
  gap: var(--sm-s4);
}
</style>
