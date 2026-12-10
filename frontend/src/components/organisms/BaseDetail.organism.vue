<script setup lang="ts" generic="Key extends string">
import { useId, watch, type VNode } from 'vue'
import { useI18n } from 'vue-i18n'
import type { DetailRow } from '../../details/model/detail-row.model'
import BaseButton from '../atoms/BaseButton.atom.vue'

const props = defineProps<{
  title: string
  sectionTitle?: string
  rows: readonly DetailRow<Key>[]
  editing?: boolean
  pending?: boolean
  actionsTarget?: string
  writeDisabled?: boolean
}>()
const emit = defineEmits<{ edit: []; save: []; cancel: [] }>()
const slots = defineSlots<
  {
    [Name in `editor-${Key}`]?: (props: {
      row: DetailRow<Key>
      inputId: string
      feedbackId: string
    }) => VNode[]
  } & {
    [Name in `feedback-${Key}`]?: (props: { feedbackId: string }) => VNode[]
  } & {
    'view-actions'?(): VNode[]
  }
>()
const { t } = useI18n()
const id = useId()

function editorName(key: Key): `editor-${Key}` {
  return `editor-${key}`
}

function feedbackName(key: Key): `feedback-${Key}` {
  return `feedback-${key}`
}

function hasEditor(row: DetailRow<Key>) {
  return Boolean(slots[editorName(row.key)])
}

watch(
  () => props.editing,
  (editing) => {
    const first = props.rows.find(hasEditor)
    if (!first) return
    const focusId = editing ? `${id}-${first.key}` : `${id}-edit`
    document.getElementById(focusId)?.focus()
  },
  { flush: 'post' },
)

function save() {
  if (props.editing && !props.pending && !props.writeDisabled) emit('save')
}
</script>

<template>
  <form
    :id="`${id}-form`"
    class="detail"
    :aria-labelledby="id"
    @submit.prevent="save"
  >
    <fieldset :disabled="pending">
      <header class="detail-header">
        <h2 :id="id">{{ title }}</h2>
        <Teleport
          defer
          :to="actionsTarget || 'body'"
          :disabled="!actionsTarget"
        >
          <div
            v-if="editing || rows.some(hasEditor)"
            class="actions"
            :class="{ toolbar: actionsTarget }"
          >
            <BaseButton
              v-if="editing || !slots['view-actions']"
              class="cancel"
              :class="{ 'reserved-action': !editing }"
              :disabled="!editing || pending"
              @click="emit('cancel')"
              >{{ t('dialog.cancel') }}</BaseButton
            >
            <BaseButton
              v-if="editing"
              type="submit"
              :form="`${id}-form`"
              :loading="pending"
              :disabled="writeDisabled"
              >{{ t('detail.save') }}</BaseButton
            >
            <BaseButton
              v-else
              :id="`${id}-edit`"
              :disabled="pending || writeDisabled"
              @click="emit('edit')"
              >{{ t('detail.edit') }}</BaseButton
            >
            <slot v-if="!editing" name="view-actions" />
          </div>
        </Teleport>
      </header>
      <h3 v-if="sectionTitle">{{ sectionTitle }}</h3>
      <dl>
        <div
          v-for="row in rows"
          :key="row.key"
          :class="{ 'full-width': row.fullWidth }"
        >
          <dt>
            <label v-if="editing && hasEditor(row)" :for="`${id}-${row.key}`">
              {{ row.label }}
            </label>
            <template v-else>{{ row.label }}</template>
          </dt>
          <dd>
            <slot
              v-if="editing && hasEditor(row)"
              :name="editorName(row.key)"
              :row="row"
              :input-id="`${id}-${row.key}`"
              :feedback-id="`${id}-${row.key}-error`"
            />
            <span v-else class="display-value">{{ row.displayValue }}</span>
            <slot
              :name="feedbackName(row.key)"
              :feedback-id="`${id}-${row.key}-error`"
            />
          </dd>
        </div>
      </dl>
    </fieldset>
  </form>
</template>

<style scoped>
.detail {
  --field-height-base-detail-local: calc(
    var(--sm-font-body) * var(--sm-leading-body) + 2 *
      (var(--sm-s2) + var(--sm-border-width))
  );

  container-type: inline-size;
  min-inline-size: 0;
  padding: var(--sm-s4);
  border: var(--sm-border-width) solid var(--sm-line);
  overflow-wrap: anywhere;
}
h2,
h3,
dl,
dd {
  margin: 0;
}
fieldset {
  min-inline-size: 0;
  margin: 0;
  padding: 0;
  border: 0;
}
.detail-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sm-s2) var(--sm-s4);
  padding-block-end: var(--sm-s3);
  margin-block-end: var(--sm-s4);
  border-block-end: var(--sm-border-width) solid var(--sm-line);
}
.actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 4.5rem), 1fr));
  gap: var(--sm-s2);
  inline-size: min(100%, 11rem);
  margin-inline-start: auto;
}
.actions.toolbar {
  display: flex;
  flex-wrap: wrap;
  inline-size: auto;
}
.actions .cancel:not(:disabled) {
  background: transparent;
  color: var(--sm-muted);
}
.actions .cancel:hover:not(:disabled) {
  background: var(--sm-subtle);
}
.reserved-action {
  visibility: hidden;
}
h3 {
  margin-block-end: var(--sm-s3);
}
dl {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--sm-s4) var(--sm-s5);
}
@container (min-width: 30rem) {
  dl {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.full-width {
  grid-column: 1 / -1;
}
dt {
  margin-block-end: var(--sm-s1);
  color: var(--sm-muted);
  font-size: var(--sm-font-label);
}
.display-value {
  display: block;
  min-block-size: var(--field-height-base-detail-local);
  padding-block: calc(var(--sm-s2) + var(--sm-border-width));
}
</style>
