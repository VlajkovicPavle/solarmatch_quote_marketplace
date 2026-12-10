<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { onBeforeRouteLeave, onBeforeRouteUpdate } from 'vue-router'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import type { QuoteDto } from '../../../quotes/dto/quote-response.dto'
import { usePendingQuoteForm } from '../../../quotes/form/use-pending-quote-form'
import {
  editableQuoteFields,
  quoteRows,
} from '../../../quotes/quote-display-fields'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import ConfirmDialog from '../../molecules/ConfirmDialog.molecule.vue'
import QuoteFieldEditor from '../../molecules/quotes/QuoteFieldEditor.molecule.vue'
import BaseDetail from '../BaseDetail.organism.vue'

const props = defineProps<{
  quote: QuoteDto
  accountId: number
  actionsTarget: string
}>()
const emit = defineEmits<{ saved: [] }>()
const { t } = useI18n()
const rows = computed(() => quoteRows(props.quote, t))
const { form, state, locked, pending, edit, save, withdraw } =
  usePendingQuoteForm(
    props.quote.id,
    props.quote.project_id,
    props.accountId,
    (action) => {
      showToast(
        ToastType.Success,
        t(action === 'edit' ? 'quotes.updated' : 'quotes.withdrawn'),
      )
      emit('saved')
    },
  )

function canNavigate() {
  return !pending.value || state.saved
}
onBeforeRouteLeave(canNavigate)
onBeforeRouteUpdate(canNavigate)
</script>

<template>
  <BaseDetail
    :title="t('quotes.detailFields')"
    :rows="rows"
    :actions-target="actionsTarget"
    :editing="state.editing"
    :pending="pending"
    :write-disabled="locked"
    novalidate
    @edit="edit(quote)"
    @save="save"
    @cancel="state.editing = false"
  >
    <template
      v-for="field in editableQuoteFields"
      :key="field"
      #[`editor-${field}`]="{ inputId, feedbackId }"
    >
      <QuoteFieldEditor
        :field="field"
        :form="form"
        :input-id="inputId"
        :feedback-id="feedbackId"
      />
    </template>
    <template #view-actions>
      <ConfirmDialog
        :title="t('quotes.withdrawTitle', { id: quote.id })"
        :description="t('quotes.withdrawDescription')"
        :confirm-label="t('quotes.withdraw')"
        @confirm="withdraw"
      >
        <template #trigger>
          <BaseButton :disabled="locked" :loading="pending">{{
            t('quotes.withdraw')
          }}</BaseButton>
        </template>
      </ConfirmDialog>
    </template>
  </BaseDetail>
  <p v-if="state.stale" role="status">{{ t('quotes.writeConflict') }}</p>
</template>
