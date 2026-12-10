import { toast } from 'vue-sonner'
import type { ToastType } from './model/toast-type.model'

export function showToast(type: ToastType, message: string) {
  return toast[type](message)
}
