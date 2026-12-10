import { useQuery } from '@tanstack/vue-query'
import { computed, reactive, ref, watch, type Ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useStatePicker } from '../../locations/use-state-picker'
import {
  isFiveDigitZip,
  isNonnegativeWholeCentAmount,
  isWithinCodePointLimit,
  nonblankCharacter,
} from '../../utils/field-validators'
import type { CreateProjectRequestDto } from '../dto/create-project-request.dto'
import type { HomeownerProjectDto } from '../dto/project-list-response.dto'
import { createProject, editProject } from '../projects.service'
import { roofTypesQuery } from '../roof-types-query.service'
import { useProjectMutation } from '../use-project-mutation'

export type TextField = 'address' | 'zip' | 'bill' | 'note'
export type ProjectField = TextField | 'state' | 'roof'

const noteLimit = 1000

function initialDraft(project?: HomeownerProjectDto) {
  return {
    address: project?.street_address ?? '',
    zip: project?.zip_code ?? '',
    state: project ? { value: project.state, label: project.state } : undefined,
    bill: project?.average_monthly_electric_bill ?? '',
    roof: project?.roof_type ?? '',
    note: project?.note ?? '',
  }
}

export function useProjectDraftForm(
  accountId: number,
  onSaved: () => void,
  project?: HomeownerProjectDto,
  editEnabled: Ref<boolean> = ref(true),
) {
  const { t } = useI18n()
  const statePicker = useStatePicker()
  const roofs = useQuery({ ...roofTypesQuery, enabled: editEnabled })
  const draft = reactive(initialDraft(project))
  const feedback = reactive({
    touched: new Set<TextField>(),
    submitted: false,
  })

  watch(editEnabled, (enabled) => {
    if (!enabled) statePicker.setOpen(false)
  })

  function resetDraft() {
    Object.assign(draft, initialDraft(project))
    statePicker.setOpen(false)
    feedback.touched.clear()
    feedback.submitted = false
  }

  const roofChoices = computed(() => {
    const items = roofs.data.value?.roof_types ?? []
    const pending = roofs.isPending.value
    const failed = roofs.isError.value
    const retrying = pending && roofs.isFetched.value
    let placeholder = 'projects.selectRoof'
    if (pending) placeholder = 'status.loading'
    else if (failed) placeholder = 'projects.optionsFailed'
    else if (!items.length) placeholder = 'projects.noOptions'
    return {
      disabled: pending || failed || !items.length,
      placeholder,
      options: items,
      showRetry: failed || retrying,
      busy: roofs.isFetching.value,
      retryBusy: (failed || retrying) && roofs.isFetching.value,
    }
  })

  const errors = computed(() => ({
    address: nonblankCharacter.test(draft.address)
      ? null
      : t('projects.addressError'),
    zip: isFiveDigitZip(draft.zip) ? null : t('projects.zipError'),
    bill: isNonnegativeWholeCentAmount(draft.bill)
      ? null
      : t('projects.billError'),
    note: isWithinCodePointLimit(draft.note, noteLimit)
      ? null
      : t('projects.noteError', { limit: noteLimit }),
  }))

  function message(field: ProjectField) {
    if (field === 'state') return draft.state ? '' : t('projects.selectState')
    if (field === 'roof') return draft.roof ? '' : t('projects.selectRoof')
    return errors.value[field] ?? ''
  }

  function showError(field: ProjectField) {
    if (field === 'state' || field === 'roof')
      return feedback.submitted && Boolean(message(field))
    return (
      (feedback.submitted || feedback.touched.has(field)) &&
      errors.value[field] !== null
    )
  }

  function save(request: CreateProjectRequestDto, signal: AbortSignal) {
    if (!project) return createProject(request, signal)
    return editProject(project.id, project.revision, request, signal)
  }

  const mutation = useProjectMutation(accountId, save, onSaved)

  function submit() {
    if (mutation.pending.value || (project && mutation.conflict.value)) return
    feedback.submitted = true
    if (!draft.state || !draft.roof) return
    if (Object.values(errors.value).some((error) => error !== null)) return
    mutation.submit({
      state: draft.state.value,
      roof_type: draft.roof,
      street_address: draft.address,
      zip_code: draft.zip,
      average_monthly_electric_bill: draft.bill,
      note: draft.note,
    })
  }

  return {
    draft,
    resetDraft,
    statePicker,
    roofChoices,
    retryRoofs: () => roofs.refetch({ cancelRefetch: false }),
    message,
    touch: (field: TextField) => feedback.touched.add(field),
    showError,
    submit,
    pending: mutation.pending,
    conflict: mutation.conflict,
  }
}
