<script setup lang="ts">
import { ref, useId, useTemplateRef } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  onBeforeRouteLeave,
  onBeforeRouteUpdate,
  useRoute,
  useRouter,
} from 'vue-router'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseDialog from '../../molecules/BaseDialog.molecule.vue'
import QuoteDraftForm from './QuoteDraftForm.organism.vue'

const props = defineProps<{
  projectId: number
  revision: number
  accountId: number
}>()
const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const formId = useId()
const open = ref(false)
const conflict = ref(false)
const showDraft = ref(true)
const form = useTemplateRef('form')
const reviewedRevision = ref(props.revision)

function canNavigate() {
  return !form.value?.pending
}
onBeforeRouteLeave(canNavigate)
onBeforeRouteUpdate(canNavigate)

function changeOpen(value: boolean) {
  if (form.value?.pending) return
  if (value) {
    reviewedRevision.value = props.revision
    showDraft.value = !conflict.value
  }
  open.value = value
}

function created() {
  open.value = false
  showToast(ToastType.Success, t('createQuote.created'))
}

function returnToProjects() {
  const { page, state } = route.query
  return router.push({ name: RouteName.Projects, query: { page, state } })
}
</script>

<template>
  <BaseDialog
    :open="open"
    :title="t('createQuote.title')"
    :description="t('createQuote.description', { id: projectId })"
    @update:open="changeOpen"
  >
    <template #trigger>
      <BaseButton>{{ t('createQuote.title') }}</BaseButton>
    </template>
    <p v-if="conflict" role="status">{{ t('createQuote.conflict') }}</p>
    <QuoteDraftForm
      v-if="showDraft"
      :id="formId"
      ref="form"
      :account-id="accountId"
      :project-id="projectId"
      :revision="reviewedRevision"
      @saved="created"
      @conflict="conflict = true"
    />
    <template #action>
      <BaseButton v-if="conflict" @click="returnToProjects">{{
        t('projects.backToProjects')
      }}</BaseButton>
      <BaseButton
        v-else
        type="submit"
        :form="formId"
        :loading="form?.pending"
        >{{ t('createQuote.title') }}</BaseButton
      >
    </template>
  </BaseDialog>
</template>
