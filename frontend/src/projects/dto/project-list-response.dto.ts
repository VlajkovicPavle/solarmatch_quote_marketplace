import * as z from 'zod/mini'
import { Role } from '../../auth/model/role.model'
import { ProjectStatus } from '../model/project-status.model'

const pageNumberSchema = z.int().check(z.gte(1))

export const installerProjectSchema = z.object({
  id: z.int(),
  revision: z.int(),
  state: z.string(),
  zip_code: z.string(),
  roof_type: z.string(),
  average_monthly_electric_bill: z.string(),
})

export const homeownerProjectSchema = z.extend(installerProjectSchema, {
  street_address: z.string(),
  note: z.string(),
  status: z.enum(ProjectStatus),
})

const pageFields = {
  page: pageNumberSchema,
  size: pageNumberSchema,
  next_page: z.nullable(pageNumberSchema),
}

export const installerProjectListResponseSchema = z.object({
  ...pageFields,
  type: z.literal(Role.Installer),
  items: z.array(installerProjectSchema),
})

export const homeownerProjectListResponseSchema = z.object({
  ...pageFields,
  type: z.literal(Role.Homeowner),
  items: z.array(homeownerProjectSchema),
})

export type HomeownerProjectListResponseDto = z.infer<
  typeof homeownerProjectListResponseSchema
>

export type HomeownerProjectDto = z.infer<typeof homeownerProjectSchema>
export type InstallerProjectDto = z.infer<typeof installerProjectSchema>
