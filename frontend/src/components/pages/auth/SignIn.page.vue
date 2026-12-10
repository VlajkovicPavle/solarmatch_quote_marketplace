<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import LoginForm from '../../organisms/auth/LoginForm.organism.vue'
import RegisterForm from '../../organisms/auth/RegisterForm.organism.vue'
import { RouteName } from '../../../router/model/route-name.model'
import PageContentLayout from '../../templates/PageContent.layout.vue'

defineOptions({ name: 'SignInPage' })

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const LOGIN_HASH = '#login'
const REGISTER_HASH = '#register'
const showRegister = computed(() => route.hash === REGISTER_HASH)
</script>

<template>
  <main class="standalone">
    <PageContentLayout class="sign-in" :title="t('brand')">
      <LoginForm v-show="!showRegister" />
      <RegisterForm
        v-show="showRegister"
        @registered="
          router.replace({
            name: RouteName.SignIn,
            hash: LOGIN_HASH,
          })
        "
      />
      <p>
        <RouterLink
          :to="{
            name: RouteName.SignIn,
            hash: showRegister ? LOGIN_HASH : REGISTER_HASH,
          }"
          aria-current-value="false"
        >
          {{ t(showRegister ? 'auth.login' : 'auth.register') }}
        </RouterLink>
      </p>
    </PageContentLayout>
  </main>
</template>

<style scoped>
.standalone {
  position: relative;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  min-block-size: 100dvh;
  padding: var(--sm-s4);
}
.standalone::after {
  position: absolute;
  z-index: -1;
  inset: 0;
  background-color: var(--sm-line);
  mask: url('../../../assets/solar-array.svg') right bottom / min(58%, 56rem)
    auto no-repeat;
  pointer-events: none;
  content: '';
}
.sign-in {
  inline-size: min(100%, 24rem);
  margin: auto;
  padding-block: var(--sm-s4);
  background-color: var(--sm-bg);
}
.sign-in :deep(h1) {
  position: relative;
  inset-block-end: var(--sm-s2);
  font-family: var(--sm-font-brand);
  font-weight: var(--sm-font-brand-weight);
}
p {
  margin-block: var(--sm-s4) 0;
}
@media (max-width: 40rem) {
  .standalone::after {
    position: static;
    flex: none;
    block-size: clamp(5rem, 24vw, 9rem);
    margin: var(--sm-s4) calc(-1 * var(--sm-s4)) calc(-1 * var(--sm-s4));
    mask-size: auto 100%;
  }
}
</style>
