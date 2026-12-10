<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { currentUserQuery } from '../../../auth/user.service'
import { CollectionStatus } from '../../../collections/model/collection-state.model'
import type { TableColumn } from '../../../collections/model/table-column.model'
import {
  DEFAULT_PAGE_SIZE,
  FIRST_PAGE,
} from '../../../collections/pagination-defaults'
import type { HomeownerProjectListResponseDto } from '../../../projects/dto/project-list-response.dto'
import { homeownerProjectsQuery } from '../../../projects/projects-query.service'
import BaseTable from '../../atoms/BaseTable.atom.vue'
import CollectionState from '../../molecules/CollectionState.molecule.vue'
import PaginationControls from '../../molecules/PaginationControls.molecule.vue'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'ProjectsPage' })
const { data: user } = useQuery({ ...currentUserQuery, enabled: false })
const { t } = useI18n()
const page = ref(FIRST_PAGE)
const { data, isError, isFetching, refetch } = useQuery(
  computed(() =>
    homeownerProjectsQuery(user.value?.id, {
      page: page.value,
      size: DEFAULT_PAGE_SIZE,
    }),
  ),
)

type ProjectRow = HomeownerProjectListResponseDto['items'][number]
const columns = computed<TableColumn<ProjectRow>[]>(() => [
  { key: 'id', label: t('projects.id') },
  { key: 'street_address', label: t('projects.address') },
  { key: 'zip_code', label: t('projects.zip') },
  { key: 'state', label: t('projects.state') },
  { key: 'roof_type', label: t('projects.roof') },
  { key: 'average_monthly_electric_bill', label: t('projects.bill') },
  { key: 'status', label: t('projects.status') },
])

const state = computed(() => {
  if (data.value?.items.length) return CollectionStatus.Ready
  if (isError.value) return CollectionStatus.Error
  if (data.value) return CollectionStatus.Empty
  return CollectionStatus.Loading
})

function retry() {
  return refetch({ cancelRefetch: false })
}
</script>

<template>
  <PageContentLayout
    class="projects-page"
    :title="t('projects.title')"
    illustrated
  >
    <div role="status">
      <p v-if="isError && state === CollectionStatus.Ready">
        {{ t('projects.stale') }}
      </p>
    </div>
    <div class="table-scroll">
      <BaseTable
        class="projects-table"
        :label="t('projects.title')"
        :columns="columns"
        :rows="data?.items ?? []"
        :row-key="(row) => row.id"
      >
        <template v-if="state !== CollectionStatus.Ready" #body-state>
          <CollectionState
            :state="state"
            :retry-pending="isFetching"
            @retry="retry"
          >
            <template #empty>{{ t('projects.empty') }}</template>
            <template #error>{{ t('projects.error') }}</template>
          </CollectionState>
        </template>
        <template #footer>
          <PaginationControls
            :page="page"
            :next-page="data?.next_page ?? null"
            :disabled="isFetching"
            @change="page = $event"
          />
        </template>
      </BaseTable>
    </div>
  </PageContentLayout>
</template>

<style scoped>
.projects-page {
  display: grid;
  grid-template-rows: auto auto minmax(0, 1fr);
  block-size: 100%;
}
.table-scroll {
  contain: size;
  display: grid;
  grid-template-columns: minmax(38rem, 1fr);
  grid-template-rows: minmax(0, 1fr);
  overflow-x: auto;
}
.table-scroll > .projects-table {
  --height-base-table-local: 100%;

  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
}
</style>
