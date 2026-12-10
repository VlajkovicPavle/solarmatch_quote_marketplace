<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type {
  ProjectField,
  TextField,
  useProjectDraftForm,
} from '../../../projects/form/use-project-draft-form'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseSelect from '../../atoms/BaseSelect.atom.vue'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import FormFeedback from '../../atoms/FormFeedback.atom.vue'
import ProjectStatePicker from './ProjectStatePicker.molecule.vue'

const { t } = useI18n()
const { field, form, inputId, feedbackId } = defineProps<{
  field: ProjectField
  form: ReturnType<typeof useProjectDraftForm>
  inputId: string
  feedbackId: string
}>()

const textAttributes = {
  address: { autocomplete: 'street-address' },
  zip: { autocomplete: 'postal-code', inputmode: 'numeric' },
  bill: { inputmode: 'decimal' },
  note: {},
} satisfies Record<
  TextField,
  { autocomplete?: string; inputmode?: 'numeric' | 'decimal' }
>
const draft = computed(() => form.draft)
const roofChoices = computed(() => form.roofChoices.value)
const roofOptions = computed(() => [
  { value: '', label: t(roofChoices.value.placeholder) },
  ...roofChoices.value.options,
])
const message = computed(() => form.message(field))
const invalid = computed(() => form.showError(field))
const describedBy = computed(() => (invalid.value ? feedbackId : undefined))
</script>

<template>
  <div class="field-editor">
    <ProjectStatePicker
      v-if="field === 'state'"
      :id="inputId"
      v-model="draft.state"
      :picker="form.statePicker"
      :placeholder="t('projects.selectState')"
      :aria-invalid="invalid"
      :aria-describedby="describedBy"
    />
    <BaseSelect
      v-else-if="field === 'roof'"
      :id="inputId"
      v-model="draft.roof"
      :options="roofOptions"
      :disabled="roofChoices.disabled"
      :aria-busy="roofChoices.busy"
      :aria-invalid="invalid"
      :aria-describedby="describedBy"
      required
    />
    <BaseTextInput
      v-else
      :id="inputId"
      v-model="draft[field]"
      v-bind="textAttributes[field]"
      :required="field !== 'note'"
      :aria-invalid="invalid"
      :aria-describedby="describedBy"
      @blur="form.touch(field)"
    />
    <div class="feedback-row">
      <FormFeedback
        :id="feedbackId"
        :class="{ hidden: !invalid }"
        role="status"
        :message="message"
      />
      <BaseButton
        v-if="field === 'roof'"
        class="retry"
        :class="{
          hidden: !roofChoices.showRetry,
          'after-error': roofChoices.showRetry && invalid,
        }"
        :loading="roofChoices.retryBusy"
        :aria-label="t('projects.retryOptions', { field: t('projects.roof') })"
        @click="form.retryRoofs()"
        >{{ t('collection.retry') }}</BaseButton
      >
    </div>
  </div>
</template>

<style scoped>
.field-editor {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--sm-s1);
}
.feedback-row {
  display: grid;
  align-items: start;
  min-block-size: 1lh;
  font-size: var(--sm-font-label);
}
.feedback-row > * {
  grid-area: 1 / 1;
}
.retry {
  justify-self: start;
}
.retry.after-error {
  grid-row: 2;
}
.hidden {
  visibility: hidden;
}
</style>
