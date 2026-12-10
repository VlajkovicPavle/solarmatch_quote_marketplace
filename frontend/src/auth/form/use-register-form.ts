import { isHTTPError } from 'ky'
import { computed, reactive, ref } from 'vue'
import { HTTP_STATUS } from '../../api/http-status'
import type { RegisterRequestDto } from '../dto/register-request.dto'
import { Role } from '../model/role.model'
import { register } from '../user.service'

enum Feedback {
  DuplicateEmail = 'auth.duplicateEmail',
  Invalid = 'auth.invalidRegistration',
  Failed = 'auth.registrationFailed',
}

export function useRegisterForm(onRegistered: () => void) {
  const form = reactive({
    role: Role.Homeowner,
    name: '',
    surname: '',
    email: '',
    password: '',
    company: '',
    pending: false,
  })
  const feedback = ref<Feedback>()
  const emailError = computed(() =>
    feedback.value === Feedback.DuplicateEmail ? feedback.value : undefined,
  )
  const submitError = computed(() =>
    emailError.value ? undefined : feedback.value,
  )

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
      onRegistered()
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

  return { form, emailError, submitError, submit }
}
