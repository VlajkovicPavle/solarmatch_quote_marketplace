<script setup lang="ts">
import { useMutation, useQuery } from '@tanstack/vue-query'
import { useI18n } from 'vue-i18n'
import { RouterView, useRouter } from 'vue-router'
import { currentUserQuery, logout } from '../../auth/user.service'
import { ToastType } from '../../notifications/model/toast-type.model'
import { showToast } from '../../notifications/toast.service'
import { RouteName } from '../../router/model/route-name.model'
import BaseButton from '../atoms/BaseButton.atom.vue'
import LoadingSpinner from '../atoms/LoadingSpinner.atom.vue'
import AppHeader from '../organisms/AppHeader.organism.vue'
import NavigationSidebar from '../organisms/NavigationSidebar.organism.vue'

defineOptions({ name: 'AppShellLayout' })

const { t } = useI18n()
const router = useRouter()
const {
  data: user,
  isError,
  isFetching,
  isSuccess,
  refetch,
} = useQuery({ ...currentUserQuery, enabled: false })

async function retrySession() {
  const result = await refetch()
  if (result.data === null) await router.replace({ name: RouteName.SignIn })
}

const { mutate: endSession, isPending: logoutPending } = useMutation({
  mutationFn: logout,
  networkMode: 'always',
  onSuccess: async () => {
    showToast(ToastType.Success, t('auth.loggedOut'))
    await router.replace({ name: RouteName.SignIn })
  },
})
</script>

<template>
  <div v-if="isSuccess && user" class="shell">
    <AppHeader
      :full-name="`${user.name} ${user.surname}`"
      :role="user.type"
      :logout-pending="logoutPending"
      @logout="endSession()"
    />
    <div class="workspace">
      <NavigationSidebar :role="user.type" />
      <main class="container">
        <RouterView :key="user.id" />
      </main>
    </div>
  </div>
  <main v-else class="container">
    <LoadingSpinner v-if="isFetching" />
    <template v-else-if="isError">
      <p>{{ t('auth.retryHelp') }}</p>
      <BaseButton :loading="isFetching" @click="retrySession">
        {{ t('auth.retry') }}
      </BaseButton>
    </template>
  </main>
</template>

<style scoped>
.shell {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  grid-template-rows: auto 1fr;
  min-block-size: 100dvh;
}
.workspace {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
}
.container {
  padding: var(--sm-shell-gutter, var(--sm-s4));
}
main {
  overflow-wrap: anywhere;
}
</style>
