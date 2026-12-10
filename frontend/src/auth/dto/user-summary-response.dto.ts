import * as z from 'zod/mini'
import { Role } from '../model/role.model'

const fields = {
  id: z.int(),
  email: z.string(),
  name: z.string(),
  surname: z.string(),
}

export const userSummarySchema = z.discriminatedUnion('type', [
  z.object({ ...fields, type: z.literal(Role.Homeowner) }),
  z.object({
    ...fields,
    type: z.literal(Role.Installer),
    company_name: z.nullable(z.string()),
  }),
])

export type UserSummaryResponseDto = z.infer<typeof userSummarySchema>
