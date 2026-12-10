<script setup lang="ts">
import { RouterView } from 'vue-router'
import { Toaster } from 'vue-sonner'
import 'vue-sonner/style.css'
import AppShellLayout from './templates/AppShell.layout.vue'
import { theme } from './theme/theme.service'
</script>

<template>
  <AppShellLayout>
    <RouterView />
  </AppShellLayout>
  <Toaster
    :theme="theme"
    :container-aria-label="$t('status.notifications')"
    :toast-options="{ closeButtonAriaLabel: $t('status.closeNotification') }"
    close-button
    rich-colors
  />
</template>
