<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { Role } from '../../../auth/model/role.model'
import { currentUserQuery } from '../../../auth/user.service'
import { ProjectStatus } from '../../../projects/model/project-status.model'
import { projectDetailQuery } from '../../../projects/projects-query.service'
import { projectListQueryParams } from '../../../projects/projects-routes'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import LoadingSpinner from '../../atoms/LoadingSpinner.atom.vue'
import DetailWithTable from '../../organisms/DetailWithTable.organism.vue'
import HomeownerProjectDetail from '../../organisms/projects/HomeownerProjectDetail.organism.vue'
import InstallerProjectDetail from '../../organisms/projects/InstallerProjectDetail.organism.vue'
import CreateQuoteDialog from '../../organisms/quotes/CreateQuoteDialog.organism.vue'
import QuoteTable from '../../organisms/quotes/QuoteTable.organism.vue'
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
const session = useQuery({ ...currentUserQuery, enabled: false })
const account = computed(() =>
  session.isSuccess.value ? session.data.value : null,
)
const detail = useQuery(
  computed(() => projectDetailQuery(account.value, Number(props.projectId))),
)
const project = computed(() =>
  detail.isSuccess.value && detail.data.value?.type === account.value?.type
    ? detail.data.value
    : undefined,
)
const listRoute = computed(() => ({
  name: RouteName.Projects,
  query: projectListQueryParams(
    props.page,
    account.value?.type === Role.Installer ? props.stateCode : undefined,
  ),
}))
</script>

<template>
  <PageContentLayout
    class="project-details-page"
    :title="t('projects.detailTitle', { id: projectId })"
  >
    <template
      v-if="
        account &&
        project?.type === Role.Installer &&
        project.status === ProjectStatus.Open
      "
      #action
    >
      <CreateQuoteDialog
        :key="`${account.id}:${project.id}`"
        :account-id="account.id"
        :project-id="project.id"
        :revision="project.revision"
      />
    </template>
    <template #toolbar><div :id="toolbarId" /></template>
    <template #intro>
      <BaseButton @click="router.push(listRoute)">{{
        t('projects.backToProjects')
      }}</BaseButton>
    </template>
    <DetailWithTable
      v-if="project && account"
      class="project-details"
      :table-title="t('quotes.title')"
    >
      <template #detail>
        <HomeownerProjectDetail
          v-if="project.type === Role.Homeowner"
          :key="`${account.id}:${project.id}:${project.status}`"
          :project="project"
          :account-id="account.id"
          :actions-target="`#${toolbarId}`"
          @saved="router.replace(listRoute)"
        />
        <InstallerProjectDetail v-else :project="project" />
      </template>
      <template #table>
        <QuoteTable
          :key="`${account.id}:${project.id}`"
          :project-id="project.id"
        />
      </template>
    </DetailWithTable>
    <LoadingSpinner
      v-else-if="detail.isEnabled.value && detail.isPending.value"
    />
    <div v-else-if="account && detail.isError.value" role="alert">
      <p>{{ t('projects.detailError') }}</p>
      <BaseButton
        :loading="detail.isFetching.value"
        @click="detail.refetch({ cancelRefetch: false })"
      >
        {{ t('collection.retry') }}
      </BaseButton>
    </div>
    <p v-else role="status">{{ t('projects.detailUnavailable') }}</p>
  </PageContentLayout>
</template>

<style scoped>
.project-details-page {
  display: flex;
  flex-direction: column;
  min-block-size: 100%;
}
.project-details {
  flex: 1;
}
</style>
