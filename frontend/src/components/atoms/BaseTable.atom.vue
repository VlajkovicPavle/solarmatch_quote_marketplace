<script setup lang="ts" generic="Row extends object">
import type { VNode } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, type RouteLocationRaw } from 'vue-router'
import type { TableColumn } from '../../collections/model/table-column.model'

defineProps<{
  rows: readonly Row[]
  columns: readonly TableColumn<Row>[]
  rowKey: (row: Row) => string | number
  rowLink?: (row: Row) => { to: RouteLocationRaw; 'aria-label': string }
  label: string
}>()
const slots = defineSlots<{
  header?(props: { column: TableColumn<Row> }): VNode[]
  cell?(props: { row: Row; column: TableColumn<Row> }): VNode[]
  'row-actions'?(props: { row: Row }): VNode[]
  'body-state'?(): VNode[]
  footer?(): VNode[]
}>()
const { t } = useI18n()
</script>

<template>
  <div class="table-frame" data-slot="table-container">
    <table data-slot="table" :aria-label="label">
      <thead data-slot="table-header">
        <tr data-slot="table-row">
          <th
            v-for="column in columns"
            :key="column.key"
            scope="col"
            data-slot="table-head"
            :aria-sort="column.sortDirection"
          >
            <slot name="header" :column="column">{{ column.label }}</slot>
          </th>
          <th v-if="slots['row-actions']" scope="col" data-slot="table-head">
            {{ t('collection.actions') }}
          </th>
        </tr>
      </thead>
      <tbody
        data-slot="table-body"
        :class="{ 'has-state': slots['body-state'] }"
      >
        <tr v-if="slots['body-state']" data-slot="table-row" class="state-row">
          <td
            class="body-state"
            data-slot="table-cell"
            :colspan="
              slots['row-actions'] ? columns.length + 1 : columns.length
            "
          >
            <slot name="body-state" />
          </td>
        </tr>
        <template v-else>
          <tr
            v-for="row in rows"
            :key="rowKey(row)"
            data-slot="table-row"
            :class="{ 'linked-row': rowLink }"
          >
            <td
              v-for="(column, index) in columns"
              :key="column.key"
              data-slot="table-cell"
            >
              <RouterLink
                v-if="rowLink && index === 0"
                class="row-link"
                v-bind="rowLink(row)"
              />
              <slot name="cell" :row="row" :column="column">{{
                row[column.key]
              }}</slot>
            </td>
            <td v-if="slots['row-actions']" data-slot="table-cell">
              <slot name="row-actions" :row="row" />
            </td>
          </tr>
        </template>
      </tbody>
    </table>
    <div v-if="slots.footer" class="table-footer">
      <slot name="footer" />
    </div>
  </div>
</template>

<style scoped>
.table-frame {
  --height-base-table-local: 16rem;

  max-inline-size: 100%;
  border: var(--sm-border-width) solid var(--sm-line);
}
.table-footer {
  padding: var(--sm-s2) var(--sm-s3);
  border-block-start: var(--sm-border-width) solid var(--sm-line);
  background: var(--sm-surface);
}
table {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  block-size: var(--height-base-table-local);
  inline-size: 100%;
  border-collapse: separate;
  border-spacing: 0;
}
thead {
  overflow: hidden;
  scrollbar-gutter: stable;
  background: var(--sm-surface);
}
thead tr {
  block-size: var(--sm-s7);
}
tbody {
  overflow: auto;
  scrollbar-gutter: stable;
}
tr {
  display: table;
  table-layout: fixed;
  inline-size: 100%;
}
tbody.has-state {
  display: flex;
  flex-direction: column;
}
.linked-row {
  position: relative;
}
.linked-row:hover,
.linked-row:focus-within {
  background: var(--sm-surface);
}
.row-link {
  position: absolute;
  inset: 0;
}
.row-link:focus-visible {
  outline-offset: calc(-1 * var(--sm-focus-width));
}
.state-row {
  margin-block: auto;
  flex: none;
}
th,
td {
  padding: var(--sm-s2) var(--sm-s3);
  border-block-end: var(--sm-border-width) solid var(--sm-line);
  text-align: start;
  overflow-wrap: anywhere;
}
.body-state {
  border-block-end: 0;
  vertical-align: middle;
  text-align: center;
}
</style>
