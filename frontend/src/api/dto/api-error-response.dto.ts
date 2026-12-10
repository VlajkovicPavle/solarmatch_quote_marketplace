import * as z from 'zod/mini'

export const apiErrorResponseSchema = z.object({
  error: z.object({
    code: z.enum(['bad_request', 'forbidden', 'not_found', 'internal_error']),
    message: z.string(),
    reference_id: z.uuid(),
  }),
})

export type ApiErrorResponseDto = z.infer<typeof apiErrorResponseSchema>
