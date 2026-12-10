<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import type { HomeownerQuoteDto } from '../../../quotes/dto/quote-response.dto'
import { useAcceptQuoteForm } from '../../../quotes/form/use-accept-quote-form'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import ConfirmDialog from '../../molecules/ConfirmDialog.molecule.vue'

const props = defineProps<{ quote: HomeownerQuoteDto; disabled: boolean }>()
const { t } = useI18n()
const { reviewed, review, confirm, pendingId } = useAcceptQuoteForm(() =>
  showToast(ToastType.Success, t('quotes.accepted')),
)

function confirmReview() {
  if (!props.disabled) confirm()
}
</script>

<template>
  <ConfirmDialog
    :title="t('quotes.acceptTitle', { id: quote.id })"
    :description="reviewed ? t('quotes.acceptDescription', reviewed) : ''"
    :confirm-label="t('quotes.accept')"
    :confirm-disabled="disabled"
    :pending="pendingId !== undefined"
    @confirm="confirmReview"
  >
    <template #trigger>
      <BaseButton
        :aria-label="t('quotes.acceptQuote', { id: quote.id })"
        :disabled="disabled"
        :loading="pendingId !== undefined"
        @click="review(quote)"
        >{{ t('quotes.accept') }}</BaseButton
      >
    </template>
  </ConfirmDialog>
</template>
