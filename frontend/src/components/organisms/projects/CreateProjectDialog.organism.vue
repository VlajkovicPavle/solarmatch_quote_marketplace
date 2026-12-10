<script setup lang="ts">
import { ref, useTemplateRef } from 'vue'
import { useI18n } from 'vue-i18n'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseDialog from '../../molecules/BaseDialog.molecule.vue'
import ProjectDraftForm from './ProjectDraftForm.organism.vue'

const { t } = useI18n()
defineProps<{ accountId: number }>()
const formId = 'create-project-form'
const open = ref(false)
const form = useTemplateRef('form')

function created() {
  open.value = false
  showToast(ToastType.Success, t('projects.created'))
}

function changeOpen(value: boolean) {
  if (!form.value?.pending) open.value = value
}
</script>

<template>
  <BaseDialog
    :open="open"
    :title="t('projects.create')"
    :description="t('projects.createDescription')"
    @update:open="changeOpen"
  >
    <template #trigger>
      <BaseButton>{{ t('projects.create') }}</BaseButton>
    </template>
    <ProjectDraftForm
      :id="formId"
      ref="form"
      :account-id="accountId"
      @saved="created"
    />
    <template #action>
      <BaseButton type="submit" :form="formId" :loading="form?.pending">{{
        t('projects.create')
      }}</BaseButton>
    </template>
  </BaseDialog>
</template>
