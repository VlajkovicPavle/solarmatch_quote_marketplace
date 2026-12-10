<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Role } from '../../../auth/model/role.model'
import { useRegisterForm } from '../../../auth/form/use-register-form'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import { nonblankPattern } from '../../../utils/field-validators'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseSelect from '../../atoms/BaseSelect.atom.vue'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import FormFeedback from '../../atoms/FormFeedback.atom.vue'

const emit = defineEmits<{ registered: [] }>()
const { t } = useI18n()
const { form, emailError, submitError, submit } = useRegisterForm(() => {
  showToast(ToastType.Success, t('auth.registered'))
  emit('registered')
})
const roleOptions = computed(() => [
  { value: Role.Homeowner, label: t('auth.homeowner') },
  { value: Role.Installer, label: t('auth.installer') },
])
</script>

<template>
  <form aria-labelledby="register-title" @submit.prevent="submit">
    <h2 id="register-title">{{ t('auth.register') }}</h2>
    <fieldset :disabled="form.pending">
      <label for="register-role">{{ t('auth.role') }}</label>
      <BaseSelect
        id="register-role"
        v-model="form.role"
        :options="roleOptions"
      />
      <label for="register-name">{{ t('auth.name') }}</label>
      <BaseTextInput
        id="register-name"
        v-model="form.name"
        autocomplete="given-name"
        :pattern="nonblankPattern"
        required
      />
      <label for="register-surname">{{ t('auth.surname') }}</label>
      <BaseTextInput
        id="register-surname"
        v-model="form.surname"
        autocomplete="family-name"
        :pattern="nonblankPattern"
        required
      />
      <label for="register-email">{{ t('auth.email') }}</label>
      <BaseTextInput
        id="register-email"
        v-model="form.email"
        type="email"
        autocomplete="email"
        maxlength="254"
        :aria-invalid="Boolean(emailError)"
        :aria-describedby="emailError ? 'register-email-error' : undefined"
        required
      />
      <FormFeedback
        id="register-email-error"
        role="alert"
        :message="emailError ? t(emailError) : undefined"
      />
      <label for="register-password">{{ t('auth.password') }}</label>
      <BaseTextInput
        id="register-password"
        v-model="form.password"
        type="password"
        autocomplete="new-password"
        :pattern="nonblankPattern"
        required
      />
      <div
        class="company-field"
        :class="{ hidden: form.role !== Role.Installer }"
      >
        <label for="register-company">{{ t('auth.company') }}</label>
        <BaseTextInput
          id="register-company"
          v-model="form.company"
          autocomplete="organization"
          :disabled="form.role !== Role.Installer"
        />
      </div>
    </fieldset>
    <FormFeedback
      role="status"
      :message="submitError ? t(submitError) : undefined"
    />
    <BaseButton type="submit" :loading="form.pending">{{
      t('auth.register')
    }}</BaseButton>
  </form>
</template>

<style scoped>
form,
fieldset,
.company-field {
  display: grid;
  gap: var(--sm-s2);
}
h2 {
  margin: 0 0 var(--sm-s2);
}
fieldset {
  min-inline-size: 0;
  padding: 0;
  margin: 0;
  border: 0;
}
.hidden {
  visibility: hidden;
}
</style>
