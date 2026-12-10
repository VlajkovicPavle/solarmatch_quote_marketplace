<script setup lang="ts">
import { isHTTPError } from 'ky'
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { HTTP_STATUS } from '../../../api/http-status'
import type { RegisterRequestDto } from '../../../auth/dto/register-request.dto'
import { Role } from '../../../auth/model/role.model'
import { register } from '../../../auth/user.service'
import { ToastType } from '../../../notifications/model/toast-type.model'
import { showToast } from '../../../notifications/toast.service'
import BaseButton from '../../atoms/BaseButton.atom.vue'
import BaseSelect from '../../atoms/BaseSelect.atom.vue'
import BaseTextInput from '../../atoms/BaseTextInput.atom.vue'
import FormFeedback from '../../atoms/FormFeedback.atom.vue'

const emit = defineEmits<{ registered: [] }>()
const { t } = useI18n()
const form = reactive({
  role: Role.Homeowner,
  name: '',
  surname: '',
  email: '',
  password: '',
  company: '',
  pending: false,
})
const roleOptions = computed(() => [
  { value: Role.Homeowner, label: t('auth.homeowner') },
  { value: Role.Installer, label: t('auth.installer') },
])

enum Feedback {
  DuplicateEmail = 'auth.duplicateEmail',
  Invalid = 'auth.invalidRegistration',
  Failed = 'auth.registrationFailed',
}

const feedback = ref<Feedback>()
const duplicateEmail = computed(
  () => feedback.value === Feedback.DuplicateEmail,
)
const submitMessage = computed(() => {
  if (!feedback.value || duplicateEmail.value) return
  return t(feedback.value)
})

function account(): RegisterRequestDto {
  const { name, surname, email, password } = form
  const fields = { name, surname, email, password }
  if (form.role === Role.Homeowner) return { ...fields, type: Role.Homeowner }
  const companyName = form.company.trim()
  if (!companyName) return { ...fields, type: Role.Installer }
  return { ...fields, type: Role.Installer, company_name: companyName }
}

async function submit() {
  if (form.pending) return
  form.pending = true
  feedback.value = undefined
  try {
    await register(account())
    form.password = ''
    showToast(ToastType.Success, t('auth.registered'))
    emit('registered')
  } catch (error) {
    const status = isHTTPError(error) ? error.response.status : undefined
    if (status === HTTP_STATUS.conflict) {
      feedback.value = Feedback.DuplicateEmail
    } else if (status === HTTP_STATUS.badRequest) {
      feedback.value = Feedback.Invalid
    } else {
      feedback.value = Feedback.Failed
    }
  } finally {
    form.pending = false
  }
}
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
        pattern=".*\S.*"
        required
      />
      <label for="register-surname">{{ t('auth.surname') }}</label>
      <BaseTextInput
        id="register-surname"
        v-model="form.surname"
        autocomplete="family-name"
        pattern=".*\S.*"
        required
      />
      <label for="register-email">{{ t('auth.email') }}</label>
      <BaseTextInput
        id="register-email"
        v-model="form.email"
        type="email"
        autocomplete="email"
        maxlength="254"
        :aria-invalid="duplicateEmail"
        :aria-describedby="duplicateEmail ? 'register-email-error' : undefined"
        required
      />
      <FormFeedback
        id="register-email-error"
        role="alert"
        :message="duplicateEmail ? t(Feedback.DuplicateEmail) : undefined"
      />
      <label for="register-password">{{ t('auth.password') }}</label>
      <BaseTextInput
        id="register-password"
        v-model="form.password"
        type="password"
        autocomplete="new-password"
        pattern=".*\S.*"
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
    <FormFeedback role="status" :message="submitMessage" />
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
