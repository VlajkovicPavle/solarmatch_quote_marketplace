<script setup lang="ts">
defineProps<{ role: 'alert' | 'status'; message?: string }>()
</script>

<template>
  <p class="form-feedback" :role="role">{{ message }}</p>
</template>

<style scoped>
.form-feedback {
  margin: 0;
  color: var(--sm-error);
}
.form-feedback:empty {
  position: absolute;
}
</style>
