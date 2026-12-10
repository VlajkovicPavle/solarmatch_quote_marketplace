<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import { Role } from '../../../auth/model/role.model'
import { currentUserQuery } from '../../../auth/user.service'
import { CollectionStatus } from '../../../collections/model/collection-state.model'
import { FIRST_PAGE } from '../../../collections/pagination-defaults'
import type { QuoteDto } from '../../../quotes/dto/quote-response.dto'
import { QuoteSort } from '../../../quotes/model/quote-sort.model'
import { quoteColumns } from '../../../quotes/quote-display-fields'
import { quotesQuery } from '../../../quotes/quotes-query.service'
import {
  quoteListRoute,
  quoteReadRequest,
  quoteSource,
} from '../../../quotes/quotes-routes'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseTable from '../../atoms/BaseTable.atom.vue'
import CollectionState from '../../molecules/CollectionState.molecule.vue'
import PaginationControls from '../../molecules/PaginationControls.molecule.vue'
import SortHeader from '../../molecules/SortHeader.molecule.vue'

const props = defineProps<{ projectId?: number }>()
const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const { data: account } = useQuery({ ...currentUserQuery, enabled: false })
const source = computed(() => quoteSource(route.query, props.projectId))
const request = computed(() =>
  quoteReadRequest(source.value, account.value?.type),
)
const { data, isFetching, isError, refetch } = useQuery(
  computed(() => quotesQuery(account.value, request.value)),
)
const columns = computed(() => quoteColumns(t, request.value.sort))
const state = computed(() => {
  if (data.value?.items.length) return CollectionStatus.Ready
  if (isError.value) return CollectionStatus.Error
  if (data.value) return CollectionStatus.Empty
  return CollectionStatus.Loading
})

function sortable(key: keyof QuoteDto): key is QuoteSort {
  if (props.projectId === undefined || account.value?.type !== Role.Homeowner)
    return false
  return Object.values(QuoteSort).some((sort) => sort === key)
}

function selectSort(key: keyof QuoteDto) {
  if (!sortable(key)) return
  return router.replace(
    quoteListRoute(source.value, {
      ...request.value,
      page: FIRST_PAGE,
      sort: key,
    }),
  )
}

function showPage(page: number) {
  return router.replace(
    quoteListRoute(source.value, { ...request.value, page }),
  )
}

function quoteDetailRoute(quoteId: number) {
  const { query } = quoteListRoute(source.value)
  if (props.projectId === undefined) {
    return {
      name: RouteName.QuoteDetails,
      params: { quoteId },
      query,
    }
  }
  return {
    name: RouteName.ProjectQuoteDetails,
    params: { projectId: props.projectId, quoteId },
    query,
  }
}
</script>

<template>
  <div class="quote-section" :class="{ embedded: projectId !== undefined }">
    <div role="status">
      <p v-if="isError && state === CollectionStatus.Ready">
        {{ t('quotes.stale') }}
        <BaseButton
          :loading="isFetching"
          @click="refetch({ cancelRefetch: false })"
        >
          {{ t('collection.retry') }}
        </BaseButton>
      </p>
    </div>
    <div class="table-scroll">
      <BaseTable
        class="quote-table"
        :label="
          t(
            projectId === undefined
              ? 'quotes.myQuotes'
              : 'quotes.projectQuotes',
          )
        "
        :rows="data?.items ?? []"
        :columns="columns"
        :row-key="(row) => row.id"
        :row-link="
          (row) => ({
            to: quoteDetailRoute(row.id),
            'aria-label': t('quotes.viewQuote', { id: row.id }),
          })
        "
      >
        <template #header="{ column }">
          <SortHeader
            v-if="sortable(column.key)"
            :label="column.label"
            :direction="column.sortDirection"
            @select="selectSort(column.key)"
          />
          <template v-else>{{ column.label }}</template>
        </template>
        <template #cell="{ row, column }">
          <template v-if="column.key === 'status'">
            {{ t(`quotes.statuses.${row.status}`) }}
          </template>
          <template v-else>{{ row[column.key] }}</template>
        </template>
        <template v-if="state !== CollectionStatus.Ready" #body-state>
          <CollectionState
            :state="state"
            :retry-pending="isFetching"
            @retry="refetch({ cancelRefetch: false })"
          >
            <template #empty>{{ t('quotes.empty') }}</template>
            <template #error>{{ t('quotes.error') }}</template>
          </CollectionState>
        </template>
        <template #footer>
          <PaginationControls
            :page="request.page"
            :next-page="data?.next_page ?? null"
            :disabled="isFetching"
            @change="showPage"
          />
        </template>
      </BaseTable>
    </div>
  </div>
</template>

<style scoped>
.quote-section {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  min-inline-size: 0;
}
.embedded {
  grid-template-rows: auto minmax(20rem, 1fr);
}
.table-scroll {
  contain: size;
  display: grid;
  grid-template-columns: minmax(38rem, 1fr);
  grid-template-rows: minmax(0, 1fr);
  overflow-x: auto;
}
.table-scroll > .quote-table {
  --height-base-table-local: 100%;

  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
}
</style>
