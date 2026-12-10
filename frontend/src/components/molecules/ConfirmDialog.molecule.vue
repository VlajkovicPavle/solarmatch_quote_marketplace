<script setup lang="ts">
import {
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogOverlay,
  AlertDialogPortal,
  AlertDialogRoot,
  AlertDialogTitle,
  AlertDialogTrigger,
} from 'reka-ui'
import { useI18n } from 'vue-i18n'
import BaseButton from '../atoms/BaseButton.atom.vue'

defineProps<{
  title: string
  description: string
  confirmLabel: string
  pending?: boolean
  confirmDisabled?: boolean
}>()
const emit = defineEmits<{ confirm: [] }>()
const { t } = useI18n()
</script>

<template>
  <AlertDialogRoot>
    <AlertDialogTrigger as-child><slot name="trigger" /></AlertDialogTrigger>
    <AlertDialogPortal>
      <AlertDialogOverlay class="dialog-overlay" />
      <AlertDialogContent class="dialog-panel">
        <AlertDialogTitle class="dialog-title">{{ title }}</AlertDialogTitle>
        <AlertDialogDescription class="dialog-description">
          {{ description }}
        </AlertDialogDescription>
        <div class="dialog-actions">
          <AlertDialogCancel as-child>
            <BaseButton class="dialog-cancel">{{
              t('dialog.cancel')
            }}</BaseButton>
          </AlertDialogCancel>
          <AlertDialogAction as-child>
            <BaseButton
              :loading="pending"
              :disabled="confirmDisabled"
              @click="emit('confirm')"
              >{{ confirmLabel }}</BaseButton
            >
          </AlertDialogAction>
        </div>
      </AlertDialogContent>
    </AlertDialogPortal>
  </AlertDialogRoot>
</template>

<style scoped src="../../styles/dialog.css"></style>
