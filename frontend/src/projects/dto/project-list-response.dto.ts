import * as z from 'zod/mini'
import { Role } from '../../auth/model/role.model'

const pageNumberSchema = z.int().check(z.gte(1))

const homeownerProjectSchema = z.object({
  id: z.int(),
  revision: z.int(),
  state: z.string(),
  zip_code: z.string(),
  roof_type: z.string(),
  average_monthly_electric_bill: z.string(),
  street_address: z.string(),
  note: z.string(),
  status: z.string(),
})

export const homeownerProjectListResponseSchema = z.object({
  type: z.literal(Role.Homeowner),
  items: z.array(homeownerProjectSchema),
  page: pageNumberSchema,
  size: pageNumberSchema,
  next_page: z.nullable(pageNumberSchema),
})

export type HomeownerProjectListResponseDto = z.infer<
  typeof homeownerProjectListResponseSchema
>
