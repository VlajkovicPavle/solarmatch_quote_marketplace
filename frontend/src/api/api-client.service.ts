import ky from 'ky'
import { appConfig } from '../config/app-config'
import { createCsrfInterceptor } from './interceptors/csrf.interceptor'
import { errorToastInterceptor } from './interceptors/error-toast.interceptor'
import { sessionExpiryInterceptor } from './interceptors/session-expiry.interceptor'

const transport = ky.create({
  prefix: appConfig.apiPrefix,
  mode: 'same-origin',
  redirect: 'error',
  retry: 0,
})

export const client = transport.extend({
  // NOTE: Interceptors
  hooks: {
    beforeRequest: [createCsrfInterceptor(transport)],
    afterResponse: [sessionExpiryInterceptor],
    beforeError: [errorToastInterceptor],
  },
})
