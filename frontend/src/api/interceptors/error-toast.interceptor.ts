import type { BeforeErrorHook } from 'ky'
import { i18n } from '../../i18n'
import { ToastType } from '../../notifications/model/toast-type.model'
import { showToast } from '../../notifications/toast.service'
import { getApiErrorDetail } from '../api-error-detail'

export const errorToastInterceptor: BeforeErrorHook = ({ error, request }) => {
  if (error.name === 'AbortError' || error === request.signal.reason) {
    return error
  }

  const message = getApiErrorDetail(error)?.message
  showToast(ToastType.Error, message || i18n.global.t('status.requestFailed'))
  return error
}
