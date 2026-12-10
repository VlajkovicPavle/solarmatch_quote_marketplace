<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { useCreateQuoteForm } from '../../../quotes/form/use-create-quote-form'
import { editableQuoteFields } from '../../../quotes/quote-display-fields'
import QuoteFieldEditor from '../../molecules/quotes/QuoteFieldEditor.molecule.vue'

const props = defineProps<{
  projectId: number
  revision: number
  accountId: number
}>()
const emit = defineEmits<{ saved: []; conflict: [] }>()
const { t } = useI18n()
const { form, submit, pending, locked } = useCreateQuoteForm(
  props.projectId,
  props.revision,
  props.accountId,
  () => emit('saved'),
  () => emit('conflict'),
)
defineExpose({ pending })
</script>

<template>
  <form class="quote-draft" novalidate :inert="locked" @submit.prevent="submit">
    <div
      v-for="field in editableQuoteFields"
      :key="field"
      class="field"
      :class="{ message: field === 'message' }"
    >
      <label :for="`quote-${field}`">{{
        t(`createQuote.fields.${field}`)
      }}</label>
      <QuoteFieldEditor
        :field="field"
        :form="form"
        :input-id="`quote-${field}`"
        :feedback-id="`quote-${field}-error`"
      />
    </div>
  </form>
</template>

<style scoped>
.quote-draft {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  gap: var(--sm-s3) var(--sm-s4);
}
.field {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--sm-s1);
  align-content: start;
}
.message {
  grid-column: 1 / -1;
}
</style>
