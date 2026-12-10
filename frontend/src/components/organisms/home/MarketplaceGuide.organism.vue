<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import BaseIcon from '../../atoms/BaseIcon.atom.vue'

const { t } = useI18n()
</script>

<template>
  <div class="marketplace-guide">
    <div class="blueprint" aria-hidden="true">
      <div class="solar-array"></div>
    </div>
    <ol class="steps">
      <li><BaseIcon name="home" /> {{ t('landing.postProject') }}</li>
      <li>
        <BaseIcon name="documentBlank" /> {{ t('landing.receiveQuotes') }}
      </li>
      <li><BaseIcon name="view" /> {{ t('landing.compareOffers') }}</li>
    </ol>
  </div>
</template>

<style scoped>
.marketplace-guide {
  container-type: inline-size;
}
.blueprint {
  --grid-line-marketplace-guide-local: color-mix(
    in srgb,
    var(--sm-accent) 10%,
    transparent
  );
  display: grid;
  place-items: center;
  padding: var(--sm-s2) var(--sm-s4);
  border: var(--sm-border-width) solid var(--sm-line);
  background-color: color-mix(in srgb, var(--sm-accent) 5%, var(--sm-bg));
  background-image:
    linear-gradient(
      to right,
      var(--grid-line-marketplace-guide-local) var(--sm-border-width),
      transparent var(--sm-border-width)
    ),
    linear-gradient(
      to bottom,
      var(--grid-line-marketplace-guide-local) var(--sm-border-width),
      transparent var(--sm-border-width)
    );
  background-size: var(--sm-s4) var(--sm-s4);
}
.solar-array {
  inline-size: 100%;
  aspect-ratio: 4 / 1;
  background-color: var(--sm-muted);
  mask: url('../../../assets/solar-array.svg') center / contain no-repeat;
}
.steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--sm-s3);
  margin: 0;
  padding: var(--sm-s3) 0 0;
  list-style: decimal-leading-zero inside;
  font-size: var(--sm-font-label);
  font-weight: 600;
}
.steps li {
  padding-block-start: var(--sm-s2);
  border-block-start: var(--sm-border-width) solid var(--sm-line);
}
.steps li::marker {
  color: var(--sm-accent);
  font-family: var(--sm-font-brand);
}
.steps svg {
  color: var(--sm-accent);
  vertical-align: text-bottom;
}
@container (max-width: 32rem) {
  .steps {
    grid-template-columns: 1fr;
  }
}
</style>
