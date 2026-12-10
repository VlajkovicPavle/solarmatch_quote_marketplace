import * as z from 'zod/mini'

const pageNumberSchema = z.number().check(z.refine(Number.isInteger), z.gte(1))

const stateSchema = z.object({
  code: z.string(),
  name: z.string(),
})

export const stateListResponseSchema = z.object({
  items: z.array(stateSchema),
  page: pageNumberSchema,
  size: pageNumberSchema,
  next_page: z.nullable(pageNumberSchema),
})

export type StateListResponseDto = z.infer<typeof stateListResponseSchema>
