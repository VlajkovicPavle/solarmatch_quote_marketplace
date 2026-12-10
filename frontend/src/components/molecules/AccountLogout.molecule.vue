<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import BaseButton from '../atoms/BaseButton.atom.vue'

defineProps<{ loading: boolean }>()
const emit = defineEmits<{ logout: [] }>()
const { t } = useI18n()
</script>

<template>
  <BaseButton :loading="loading" @click="emit('logout')">
    {{ t('auth.logout') }}
  </BaseButton>
</template>
