<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { Role } from '../../../auth/model/role.model'
import { currentUserQuery } from '../../../auth/user.service'
import { QuoteStatus } from '../../../quotes/model/quote-status.model'
import { quoteRows } from '../../../quotes/quote-display-fields'
import {
  quoteAddressQuery,
  quotesQuery,
} from '../../../quotes/quotes-query.service'
import {
  quoteListRoute,
  quoteReadRequest,
  type QuoteSource,
} from '../../../quotes/quotes-routes'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import LoadingSpinner from '../../atoms/LoadingSpinner.atom.vue'
import BaseDetail from '../../organisms/BaseDetail.organism.vue'
import PendingQuoteDetail from '../../organisms/quotes/PendingQuoteDetail.organism.vue'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'QuoteDetailsPage' })
const props = defineProps<{ quoteId: string; source: QuoteSource }>()
const router = useRouter()
const toolbarId = 'quote-detail-actions'
const { t } = useI18n()
const { data: account } = useQuery({ ...currentUserQuery, enabled: false })
const canRead = computed(() => {
  const { projectId } = props.source
  if (projectId === undefined) return account.value?.type === Role.Installer
  return (
    Boolean(account.value) && Number.isSafeInteger(projectId) && projectId > 0
  )
})
const { data, isError, isPending, isFetching, refetch } = useQuery(
  computed(() => ({
    ...quotesQuery(
      canRead.value ? account.value : null,
      quoteReadRequest(props.source, account.value?.type),
    ),
    refetchOnMount: false,
  })),
)
const selected = computed(() =>
  data.value?.items.find((quote) => String(quote.id) === props.quoteId),
)
const showAddress = computed(
  () =>
    account.value?.type === Role.Installer &&
    selected.value?.status === QuoteStatus.Accepted,
)
const address = useQuery(
  computed(() => quoteAddressQuery(account.value, selected.value)),
)
const {
  data: addressData,
  isError: addressError,
  isPending: addressPending,
  isFetching: addressFetching,
} = address
const rows = computed(() => {
  if (!selected.value) return []
  const fields = quoteRows(selected.value, t)
  if (showAddress.value && addressData.value && !addressError.value) {
    fields.push({
      key: 'street_address',
      label: t('projects.address'),
      displayValue: addressData.value.street_address,
    })
  }
  return fields
})
</script>

<template>
  <PageContentLayout :title="t('quotes.detailTitle', { id: quoteId })">
    <template #toolbar><div :id="toolbarId" /></template>
    <template #intro>
      <BaseButton @click="router.push(quoteListRoute(source))">
        {{
          t(
            source.projectId === undefined
              ? 'quotes.backToQuotes'
              : 'quotes.backToProject',
          )
        }}
      </BaseButton>
    </template>
    <template v-if="selected && canRead">
      <PendingQuoteDetail
        v-if="
          account?.type === Role.Installer &&
          selected.status === QuoteStatus.Pending
        "
        :key="`${account.id}:${selected.id}`"
        :quote="selected"
        :account-id="account.id"
        :actions-target="`#${toolbarId}`"
        @saved="router.replace(quoteListRoute(source))"
      />
      <BaseDetail v-else :title="t('quotes.detailFields')" :rows="rows" />
      <LoadingSpinner v-if="showAddress && addressPending" />
      <div v-else-if="showAddress && addressError" role="alert">
        <p>{{ t('quotes.addressError') }}</p>
        <BaseButton
          :loading="addressFetching"
          @click="address.refetch({ cancelRefetch: false })"
          >{{ t('collection.retry') }}</BaseButton
        >
      </div>
    </template>
    <LoadingSpinner v-else-if="canRead && isPending" />
    <div v-else-if="canRead && isError" role="alert">
      <p>{{ t('quotes.error') }}</p>
      <BaseButton
        :loading="isFetching"
        @click="refetch({ cancelRefetch: false })"
        >{{ t('collection.retry') }}</BaseButton
      >
    </div>
    <p v-else role="status">{{ t('quotes.unavailable') }}</p>
  </PageContentLayout>
</template>
