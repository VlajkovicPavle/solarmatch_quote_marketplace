<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type {
  QuoteField,
  useQuoteTermsForm,
} from '../../../quotes/form/use-quote-terms-form'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import FormFeedback from '../../atoms/FormFeedback.atom.vue'

const { field, form, inputId, feedbackId } = defineProps<{
  field: QuoteField
  form: ReturnType<typeof useQuoteTermsForm>
  inputId: string
  feedbackId: string
}>()
const { t } = useI18n()
const draft = computed(() => form.draft)
const invalid = computed(() => form.showError(field))
const inputModes: Partial<Record<QuoteField, 'numeric' | 'decimal'>> = {
  system_size_kw: 'decimal',
  total_price: 'decimal',
  estimated_annual_production_kwh: 'decimal',
  panel_count: 'numeric',
  warranty_years: 'numeric',
}
</script>

<template>
  <div class="field-editor">
    <BaseTextInput
      :id="inputId"
      v-model="draft[field]"
      :inputmode="inputModes[field]"
      :required="field !== 'message'"
      :aria-invalid="invalid"
      :aria-describedby="invalid ? feedbackId : undefined"
      @blur="form.touch(field)"
    />
    <FormFeedback
      v-if="field !== 'message'"
      :id="feedbackId"
      role="status"
      class="feedback"
      :class="{ hidden: !invalid }"
      :message="t(`createQuote.errors.${field}`)"
    />
  </div>
</template>

<style scoped>
.field-editor {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--sm-s1);
}
.feedback {
  font-size: var(--sm-font-label);
}
.hidden {
  visibility: hidden;
}
</style>
