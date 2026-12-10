<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { Role } from '../../../auth/model/role.model'
import { currentUserQuery } from '../../../auth/user.service'
import { FIRST_PAGE } from '../../../collections/pagination-defaults'
import { QuoteStatus } from '../../../quotes/model/quote-status.model'
import {
  positiveInteger,
  quoteListRoute,
  type QuoteSource,
} from '../../../quotes/quotes-routes'
import BaseSelect from '../../atoms/BaseSelect.atom.vue'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import QuoteTable from '../../organisms/quotes/QuoteTable.organism.vue'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'QuotesPage' })
const props = defineProps<{ source: QuoteSource }>()
const router = useRouter()
const { t } = useI18n()
const { data: account } = useQuery({ ...currentUserQuery, enabled: false })
const installer = computed(() => account.value?.type === Role.Installer)
const statuses = computed(() => [
  { value: '', label: t('quotes.allStatuses') },
  ...Object.values(QuoteStatus).map((value) => ({
    value,
    label: t(`quotes.statuses.${value}`),
  })),
])

function changeStatus(value: string) {
  const status = Object.values(QuoteStatus).find((option) => option === value)
  return router.replace(
    quoteListRoute(props.source, {
      ...props.source.request,
      page: FIRST_PAGE,
      status,
    }),
  )
}

function changeProject(event: Event) {
  const input = event.target
  if (!(input instanceof HTMLInputElement)) return
  const projectId = positiveInteger(input.value)
  if (input.value && projectId === undefined) {
    input.setCustomValidity(t('quotes.projectIdError'))
    input.reportValidity()
    return
  }
  if (projectId === props.source.request.project_id) return
  return router.replace(
    quoteListRoute(props.source, {
      ...props.source.request,
      page: FIRST_PAGE,
      project_id: projectId,
    }),
  )
}

function resetValidity(event: Event) {
  if (event.target instanceof HTMLInputElement)
    event.target.setCustomValidity('')
}
</script>

<template>
  <PageContentLayout
    class="quotes-page"
    :title="t('quotes.myQuotes')"
    illustrated
  >
    <template v-if="installer" #action>
      <div class="filters">
        <label>
          {{ t('quotes.filterByStatus') }}
          <BaseSelect
            :model-value="source.request.status ?? ''"
            :options="statuses"
            @update:model-value="changeStatus"
          />
        </label>
        <label>
          {{ t('quotes.filterByProject') }}
          <BaseTextInput
            :model-value="String(source.request.project_id ?? '')"
            type="text"
            inputmode="numeric"
            :placeholder="t('quotes.allProjects')"
            @input="resetValidity"
            @change="changeProject"
            @keydown.enter.prevent="changeProject"
          />
        </label>
      </div>
    </template>
    <QuoteTable v-if="installer" />
    <p v-else role="status">{{ t('quotes.installerOnly') }}</p>
  </PageContentLayout>
</template>

<style scoped>
.quotes-page {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  block-size: 100%;
}
.filters {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: var(--sm-s2);
}
label {
  display: grid;
  gap: var(--sm-s1);
  max-inline-size: 100%;
}
label input {
  inline-size: min(100%, 12rem);
}
</style>
