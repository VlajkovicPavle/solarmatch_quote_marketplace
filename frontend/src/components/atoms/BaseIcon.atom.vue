<script setup lang="ts">
// IBM Carbon Icons, Apache-2.0. https://github.com/carbon-design-system/carbon/tree/main/packages/icons
const iconPaths = {
  documentBlank:
    'm25.7 9.3l-7-7A.9.9 0 0 0 18 2H8a2.006 2.006 0 0 0-2 2v24a2.006 2.006 0 0 0 2 2h16a2.006 2.006 0 0 0 2-2V10a.9.9 0 0 0-.3-.7M18 4.4l5.6 5.6H18ZM24 28H8V4h8v6a2.006 2.006 0 0 0 2 2h6Z',
  warning:
    'M16 2a14 14 0 1 0 14 14A14 14 0 0 0 16 2m0 26a12 12 0 1 1 12-12a12 12 0 0 1-12 12M15 8h2v11h-2zm1 14a1.5 1.5 0 1 0 1.5 1.5A1.5 1.5 0 0 0 16 22',
  view: 'M30.94 15.66A16.69 16.69 0 0 0 16 5A16.69 16.69 0 0 0 1.06 15.66a1 1 0 0 0 0 .68A16.69 16.69 0 0 0 16 27a16.69 16.69 0 0 0 14.94-10.66a1 1 0 0 0 0-.68M16 25c-5.3 0-10.9-3.93-12.93-9C5.1 10.93 10.7 7 16 7s10.9 3.93 12.93 9C26.9 21.07 21.3 25 16 25M16 10a6 6 0 1 0 6 6a6 6 0 0 0-6-6m0 10a4 4 0 1 1 4-4a4 4 0 0 1-4 4',
  home: 'M16.612 2.214a1.01 1.01 0 0 0-1.242 0L1 13.419l1.243 1.572L4 13.621V26a2.004 2.004 0 0 0 2 2h20a2.004 2.004 0 0 0 2-2V13.63L29.757 15L31 13.428ZM18 26h-4v-8h4Zm2 0v-8a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v8H6V12.062l10-7.79l10 7.8V26Z',
  // SolarMatch hard hat, drawn on the same 32-unit grid.
  hardHat:
    'M12 5h8v2a12 12 0 0 1 8 11.3V20h2v7H2v-7h2v-1.7A12 12 0 0 1 12 7Zm2 2v7h-2V9.2a10 10 0 0 0-6 9.1V20h20v-1.7a10 10 0 0 0-6-9.1V14h-2V7ZM4 22v3h24v-3Z',
  panelClose:
    'M28 4H4c-1.1 0-2 .9-2 2v20c0 1.1.9 2 2 2h24c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2M10 26H4V6h6zm18-11H17.8l3.6-3.6L20 10l-6 6l6 6l1.4-1.4l-3.6-3.6H28v9H12V6h16z',
  panelOpen:
    'M28 4H4c-1.1 0-2 .9-2 2v20c0 1.1.9 2 2 2h24c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2M10 26H4V6h6zm18 0H12v-9h10.2l-3.6 3.6L20 22l6-6l-6-6l-1.4 1.4l3.6 3.6H12V6h16z',
  solar:
    'M30 26V14H13v12h5v2H2v2h28v-2h-5v-2Zm-5-2v-3h3v3Zm-2-3v3h-3v-3Zm-3-2v-3h3v3Zm8 0h-3v-3h3Zm-10-3v3h-3v-3Zm-3 8v-3h3v3Zm8 4h-3v-2h3ZM9.333 14.981A4 4 0 1 1 16 12h-2a2 2 0 1 0-3.333 1.49ZM11 2h2v4h-2zm-9 9h4v2H2zm2.222-5.364l1.414-1.414L8.464 7.05L7.05 8.464zM16.95 8.464L15.536 7.05l2.828-2.828l1.414 1.414z',
  theme:
    'M15 2h2v3h-2zm12 13h3v2h-3zM15 27h2v3h-2zM2 15h3v2H2zm3.45-8.117L6.864 5.47l2.122 2.12L7.57 9.004zM23 7.581l2.12-2.121l1.414 1.414l-2.121 2.122zm.002 16.835l1.414-1.414l2.122 2.122l-1.414 1.414zM5.47 25.13L7.59 23L9 24.42l-2.12 2.12zM16 8a8 8 0 1 0 8 8a8 8 0 0 0-8-8m0 14a6 6 0 0 1 0-12Z',
}

defineProps<{ name: keyof typeof iconPaths }>()
</script>

<template>
  <svg class="icon" viewBox="0 0 32 32" aria-hidden="true" focusable="false">
    <path :d="iconPaths[name]" />
  </svg>
</template>

<style scoped>
.icon {
  --size-base-icon-local: 1.125rem;

  inline-size: var(--size-base-icon-local);
  block-size: var(--size-base-icon-local);
  fill: currentColor;
  flex: none;
}
</style>
