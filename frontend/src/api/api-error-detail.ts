import { isHTTPError } from 'ky'
import {
  apiErrorResponseSchema,
  type ApiErrorResponseDto,
} from './dto/api-error-response.dto'

export function getApiErrorDetail(
  error: Error,
): ApiErrorResponseDto['error'] | undefined {
  if (!isHTTPError(error)) return
  const result = apiErrorResponseSchema.safeParse(error.data)
  return result.data?.error
}
