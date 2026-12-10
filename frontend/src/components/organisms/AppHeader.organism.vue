<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import AccountLogout from '../molecules/AccountLogout.molecule.vue'
import ThemeSelect from '../molecules/ThemeSelect.molecule.vue'

defineProps<{
  fullName: string | null
  logoutPending: boolean
}>()
const emit = defineEmits<{
  logout: []
}>()
const { t } = useI18n()
</script>

<template>
  <header>
    <div class="masthead">
      <div class="identity">
        <span class="wordmark">
          <img class="brand-mark" src="/solarmatch-mark.svg" alt="" />
          {{ t('brand') }}
        </span>
        <span v-if="fullName !== null" class="user-name">{{ fullName }}</span>
      </div>
      <div class="actions">
        <ThemeSelect />
        <AccountLogout
          v-if="fullName !== null"
          :loading="logoutPending"
          @logout="emit('logout')"
        />
      </div>
    </div>
  </header>
</template>

<style scoped>
header {
  border-bottom: var(--sm-border-width) solid var(--sm-shell-line);
}
.masthead {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sm-s2);
  min-height: var(--sm-s7);
  padding-inline: var(--sm-shell-gutter, var(--sm-s3));
}
.identity,
.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sm-s2);
}
.identity {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}
.actions {
  margin-inline-start: auto;
  justify-content: flex-end;
}
.wordmark {
  display: inline-flex;
  align-items: center;
  gap: var(--sm-s2);
  font-family: var(--sm-font-brand);
  font-weight: var(--sm-font-brand-weight);
  font-size: 1.125rem;
}
.brand-mark {
  inline-size: var(--sm-s5);
  block-size: var(--sm-s5);
}
.user-name {
  border-inline-start: var(--sm-border-width) solid var(--sm-shell-line);
  padding-inline-start: var(--sm-s2);
  font-weight: 600;
}
</style>
