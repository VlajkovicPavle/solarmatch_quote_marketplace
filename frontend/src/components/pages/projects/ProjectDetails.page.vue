<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { Role } from '../../../auth/model/role.model'
import { currentUserQuery } from '../../../auth/user.service'
import { DEFAULT_PAGE_SIZE } from '../../../collections/pagination-defaults'
import { projectsQuery } from '../../../projects/projects-query.service'
import { projectListQueryParams } from '../../../projects/projects-routes'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import LoadingSpinner from '../../atoms/LoadingSpinner.atom.vue'
import HomeownerProjectDetail from '../../organisms/projects/HomeownerProjectDetail.organism.vue'
import InstallerProjectDetail from '../../organisms/projects/InstallerProjectDetail.organism.vue'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'ProjectDetailsPage' })
const props = defineProps<{
  projectId: string
  page: number
  stateCode?: string
}>()
const router = useRouter()
const toolbarId = 'project-detail-actions'
const { t } = useI18n()
const { data: account } = useQuery({ ...currentUserQuery, enabled: false })
const stateFilter = computed(() =>
  account.value?.type === Role.Installer ? props.stateCode : undefined,
)
const { data, isError, isPending, isFetching, refetch } = useQuery(
  computed(() => ({
    ...projectsQuery(account.value, {
      page: props.page,
      size: DEFAULT_PAGE_SIZE,
      state: stateFilter.value,
    }),
    refetchOnMount: false,
  })),
)
function findSelected<Project extends { id: number }>(projects: Project[]) {
  return projects.find((project) => String(project.id) === props.projectId)
}
const selected = computed(() => {
  const page = data.value
  const user = account.value
  if (!page || !user || page.type !== user.type) return undefined
  if (page.type === Role.Homeowner) {
    return { homeowner: findSelected(page.items), accountId: user.id }
  }
  return { installer: findSelected(page.items) }
})
const listRoute = computed(() => ({
  name: RouteName.Projects,
  query: projectListQueryParams(props.page, stateFilter.value),
}))
</script>

<template>
  <PageContentLayout :title="t('projects.detailTitle', { id: projectId })">
    <template #toolbar><div :id="toolbarId" /></template>
    <template #intro>
      <BaseButton @click="router.push(listRoute)">{{
        t('projects.backToProjects')
      }}</BaseButton>
    </template>
    <HomeownerProjectDetail
      v-if="selected?.homeowner"
      :key="`${selected.accountId}:${selected.homeowner.id}`"
      :project="selected.homeowner"
      :account-id="selected.accountId"
      :actions-target="`#${toolbarId}`"
      @saved="router.replace(listRoute)"
    />
    <InstallerProjectDetail
      v-else-if="selected?.installer"
      :project="selected.installer"
    />
    <LoadingSpinner v-else-if="account && isPending" />
    <div v-else-if="account && isError" role="alert">
      <p>{{ t('projects.error') }}</p>
      <BaseButton
        :loading="isFetching"
        @click="refetch({ cancelRefetch: false })"
      >
        {{ t('collection.retry') }}
      </BaseButton>
    </div>
    <p v-else role="status">{{ t('projects.unavailable') }}</p>
  </PageContentLayout>
</template>
