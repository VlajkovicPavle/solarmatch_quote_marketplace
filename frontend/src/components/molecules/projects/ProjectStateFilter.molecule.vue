<script setup lang="ts">
import { computed, useId } from 'vue'
import { useI18n } from 'vue-i18n'
import { useStatePicker } from '../../../locations/use-state-picker'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import ProjectStatePicker from './ProjectStatePicker.molecule.vue'

const { stateCode = undefined } = defineProps<{ stateCode?: string }>()
const emit = defineEmits<{ change: [stateCode?: string] }>()
const { t } = useI18n()
const inputId = useId()
const picker = useStatePicker()
const selected = computed(() =>
  stateCode ? { value: stateCode, label: stateCode } : undefined,
)

function clearFilter() {
  picker.setOpen(false)
  emit('change')
}
</script>

<template>
  <div class="state-filter">
    <div class="picker">
      <label :id="`${inputId}-label`" :for="inputId">{{
        t('projects.filterByState')
      }}</label>
      <ProjectStatePicker
        :id="inputId"
        :aria-labelledby="`${inputId}-label`"
        tabindex="0"
        :model-value="selected"
        :picker="picker"
        :placeholder="t('projects.allStates')"
        @update:model-value="emit('change', $event?.value)"
      />
    </div>
    <BaseButton :disabled="!stateCode" @click="clearFilter">
      {{ t('projects.clearStateFilter') }}
    </BaseButton>
  </div>
</template>

<style scoped>
.state-filter {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: var(--sm-s2);
}
.picker {
  display: grid;
  gap: var(--sm-s1);
  inline-size: min(100%, 18rem);
}
</style>
