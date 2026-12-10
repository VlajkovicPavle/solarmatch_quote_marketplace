<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { currentUserQuery } from '../../../auth/user.service'
import { Role } from '../../../auth/model/role.model'
import { CollectionStatus } from '../../../collections/model/collection-state.model'
import type { TableColumn } from '../../../collections/model/table-column.model'
import {
  DEFAULT_PAGE_SIZE,
  FIRST_PAGE,
} from '../../../collections/pagination-defaults'
import type {
  HomeownerProjectDto,
  InstallerProjectDto,
} from '../../../projects/dto/project-list-response.dto'
import {
  homeownerFields,
  installerFields,
} from '../../../projects/project-display-fields'
import { projectsQuery } from '../../../projects/projects-query.service'
import { projectListQueryParams } from '../../../projects/projects-routes'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseTable from '../../atoms/BaseTable.atom.vue'
import CollectionState from '../../molecules/CollectionState.molecule.vue'
import PaginationControls from '../../molecules/PaginationControls.molecule.vue'
import ProjectStateFilter from '../../molecules/projects/ProjectStateFilter.molecule.vue'
import CreateProjectDialog from '../../organisms/projects/CreateProjectDialog.organism.vue'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'ProjectsPage' })
const { data: user } = useQuery({ ...currentUserQuery, enabled: false })
const { t } = useI18n()
const props = defineProps<{ page: number; stateCode?: string }>()
const router = useRouter()
const installer = computed(() => user.value?.type === Role.Installer)
const stateFilter = computed(() =>
  installer.value ? props.stateCode : undefined,
)
const title = computed(() =>
  t(installer.value ? 'projects.openTitle' : 'projects.title'),
)
const { data, isError, isFetching, refetch } = useQuery(
  computed(() =>
    projectsQuery(user.value, {
      page: props.page,
      size: DEFAULT_PAGE_SIZE,
      state: stateFilter.value,
    }),
  ),
)

type ProjectRow = InstallerProjectDto & Partial<HomeownerProjectDto>
const columns = computed<TableColumn<ProjectRow>[]>(() => {
  const fields = installer.value ? installerFields : homeownerFields
  return fields
    .filter(({ key }) => key !== 'revision' && key !== 'note')
    .map(({ key, label }) => ({
      key,
      label: t(
        key === 'average_monthly_electric_bill' ? 'projects.bill' : label,
      ),
    }))
})

const state = computed(() => {
  if (data.value?.items.length) return CollectionStatus.Ready
  if (isError.value) return CollectionStatus.Error
  if (data.value) return CollectionStatus.Empty
  return CollectionStatus.Loading
})

function retry() {
  return refetch({ cancelRefetch: false })
}

function showPage(page: number, stateCode?: string) {
  return router.replace({
    name: RouteName.Projects,
    query: projectListQueryParams(page, stateCode),
  })
}

function viewProject(projectId: number) {
  return router.push({
    name: RouteName.ProjectDetails,
    params: { projectId },
    query: projectListQueryParams(props.page, stateFilter.value),
  })
}
</script>

<template>
  <PageContentLayout class="projects-page" :title="title" illustrated>
    <template #action>
      <CreateProjectDialog
        v-if="user?.type === Role.Homeowner"
        :key="user.id"
        :account-id="user.id"
      />
      <ProjectStateFilter
        v-else-if="installer"
        :state-code="stateFilter"
        @change="showPage(FIRST_PAGE, $event)"
      />
    </template>
    <div role="status">
      <p v-if="isError && state === CollectionStatus.Ready">
        {{ t('projects.stale') }}
      </p>
    </div>
    <div class="table-scroll">
      <BaseTable
        class="projects-table"
        :label="title"
        :columns="columns"
        :rows="data?.items ?? []"
        :row-key="(row) => row.id"
      >
        <template #row-actions="{ row }">
          <BaseButton
            :aria-label="t('projects.viewProject', { id: row.id })"
            @click="viewProject(row.id)"
            >{{ t('projects.view') }}</BaseButton
          >
        </template>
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
            @change="showPage($event, stateFilter)"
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
