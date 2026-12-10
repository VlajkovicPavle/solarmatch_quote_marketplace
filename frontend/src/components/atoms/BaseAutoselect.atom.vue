<script setup lang="ts">
import {
  ComboboxContent,
  ComboboxInput,
  ComboboxItem,
  ComboboxRoot,
  ComboboxTrigger,
} from 'reka-ui'
import { useI18n } from 'vue-i18n'
import BaseButton from './BaseButton.atom.vue'

defineOptions({ inheritAttrs: false })
type Option = { value: string; label: string }
const selection = defineModel<Option>()
const open = defineModel<boolean>('open', { required: true })
defineProps<{
  options: Option[]
  placeholder: string
  searchLabel: string
  busy: boolean
  failed: boolean
}>()
const emit = defineEmits<{ search: [text: string] }>()
const { t } = useI18n()
</script>

<template>
  <ComboboxRoot
    v-model="selection"
    v-model:open="open"
    as-child
    by="value"
    ignore-filter
    :reset-search-term-on-select="false"
    :reset-search-term-on-blur="false"
  >
    <div class="base-autoselect">
      <ComboboxTrigger as-child>
        <BaseButton class="trigger" v-bind="$attrs">
          {{ selection?.label ?? placeholder }}
          <span aria-hidden="true">▾</span>
        </BaseButton>
      </ComboboxTrigger>
      <div v-if="open" class="popup">
        <ComboboxContent>
          <ComboboxInput
            class="search"
            :placeholder="searchLabel"
            :aria-label="searchLabel"
            @update:model-value="emit('search', $event)"
          />
          <p
            v-if="busy || failed || !options.length"
            class="message"
            role="status"
          >
            {{
              t(
                busy
                  ? 'status.loading'
                  : failed
                    ? 'collection.error'
                    : 'collection.empty',
              )
            }}
          </p>
          <div v-else class="options">
            <ComboboxItem
              v-for="option in options"
              :key="option.value"
              :value="option"
              class="option"
            >
              {{ option.label }}
            </ComboboxItem>
          </div>
        </ComboboxContent>
        <slot name="actions" />
      </div>
    </div>
  </ComboboxRoot>
</template>

<style scoped>
.base-autoselect {
  position: relative;
}
.trigger,
.search {
  width: 100%;
  padding: var(--sm-s2);
  border: var(--sm-border-width) solid var(--sm-field-line);
  background: var(--sm-surface);
  color: var(--sm-text);
}
.trigger {
  justify-content: space-between;
}
.popup {
  position: absolute;
  z-index: 1;
  inset-inline: 0;
  inset-block-start: 100%;
  padding: var(--sm-s1);
  border: var(--sm-border-width) solid var(--sm-field-line);
  background: var(--sm-bg);
}
.options {
  max-height: 10rem;
  overflow-y: auto;
}
.option,
.message {
  margin: 0;
  padding: var(--sm-s2);
}
.option[data-highlighted] {
  background: var(--sm-subtle);
}
</style>
