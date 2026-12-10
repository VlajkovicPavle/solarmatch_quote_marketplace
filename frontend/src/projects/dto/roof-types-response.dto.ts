import * as z from 'zod/mini'

export const roofTypesResponseSchema = z.object({
  roof_types: z.array(z.object({ value: z.string(), label: z.string() })),
})

export type RoofTypesResponseDto = z.infer<typeof roofTypesResponseSchema>
