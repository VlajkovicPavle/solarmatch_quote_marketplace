<script setup lang="ts">
import {
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogOverlay,
  DialogPortal,
  DialogRoot,
  DialogTitle,
  DialogTrigger,
} from 'reka-ui'
import { useI18n } from 'vue-i18n'
import BaseButton from '../atoms/BaseButton.atom.vue'

defineProps<{ title: string; description: string }>()
const open = defineModel<boolean>('open', { default: false })
const { t } = useI18n()
</script>

<template>
  <DialogRoot v-model:open="open">
    <DialogTrigger as-child><slot name="trigger" /></DialogTrigger>
    <DialogPortal>
      <DialogOverlay class="dialog-overlay" />
      <DialogContent class="dialog-panel">
        <DialogTitle class="dialog-title">{{ title }}</DialogTitle>
        <DialogDescription class="dialog-description">
          {{ description }}
        </DialogDescription>
        <slot />
        <div class="dialog-actions">
          <DialogClose as-child>
            <BaseButton class="dialog-cancel">{{
              t('dialog.cancel')
            }}</BaseButton>
          </DialogClose>
          <slot name="action" />
        </div>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>

<style scoped src="../../styles/dialog.css"></style>
