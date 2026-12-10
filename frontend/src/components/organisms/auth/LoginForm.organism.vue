<script setup lang="ts">
import { reactive } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  isNavigationFailure,
  NavigationFailureType,
  useRoute,
  useRouter,
} from 'vue-router'
import { login } from '../../../auth/user.service'
import { RouteName } from '../../../router/model/route-name.model'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import FormFeedback from '../../atoms/FormFeedback.atom.vue'

const { t } = useI18n()
const router = useRouter()
const route = useRoute()
const form = reactive({
  email: '',
  password: '',
  pending: false,
  failed: false,
})

async function submit() {
  if (form.pending) return
  form.pending = true
  form.failed = false
  try {
    await login(form.email, form.password)
    if (route.name !== RouteName.SignIn) return
    const result = await router.replace({ name: RouteName.Home })
    if (isNavigationFailure(result, NavigationFailureType.cancelled)) return
    const roleDenied = isNavigationFailure(
      result,
      NavigationFailureType.aborted,
    )
    if (!roleDenied && router.currentRoute.value.name === RouteName.SignIn) {
      form.failed = true
    }
  } catch {
    form.failed = true
  } finally {
    form.pending = false
  }
}
</script>

<template>
  <form aria-labelledby="login-title" @submit.prevent="submit">
    <h2 id="login-title">{{ t('auth.login') }}</h2>
    <label for="login-email">{{ t('auth.email') }}</label>
    <BaseTextInput
      id="login-email"
      v-model="form.email"
      type="email"
      autocomplete="username"
      required
    />
    <label for="login-password">{{ t('auth.password') }}</label>
    <BaseTextInput
      id="login-password"
      v-model="form.password"
      type="password"
      autocomplete="current-password"
      required
    />
    <FormFeedback
      role="alert"
      :message="form.failed ? t('auth.failed') : undefined"
    />
    <BaseButton class="submit-button" type="submit" :loading="form.pending">
      {{ t('auth.login') }}
    </BaseButton>
  </form>
</template>

<style scoped>
form {
  display: grid;
  gap: var(--sm-s2);
}
h2 {
  margin: 0 0 var(--sm-s2);
}
.submit-button {
  margin-block-start: var(--sm-s3);
}
</style>
