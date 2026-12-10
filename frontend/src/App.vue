<script setup lang="ts">
import { RouterView } from 'vue-router'
import { Toaster } from 'vue-sonner'
import 'vue-sonner/style.css'
import { theme } from './theme/theme.service'
</script>

<template>
  <RouterView />
  <Toaster
    :theme="theme"
    :container-aria-label="$t('status.notifications')"
    :toast-options="{ closeButtonAriaLabel: $t('status.closeNotification') }"
    close-button
    rich-colors
  />
</template>
