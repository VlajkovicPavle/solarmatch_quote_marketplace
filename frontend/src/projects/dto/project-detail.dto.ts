import * as z from 'zod/mini'
import { Role } from '../../auth/model/role.model'
import { ProjectStatus } from '../model/project-status.model'
import {
  homeownerProjectSchema,
  installerProjectSchema,
} from './project-list-response.dto'

const installerProjectDetailSchema = z.extend(installerProjectSchema, {
  type: z.literal(Role.Installer),
  status: z.enum(ProjectStatus),
  street_address: z.optional(z.string()),
})

export const projectDetailSchema = z.discriminatedUnion('type', [
  z.extend(homeownerProjectSchema, { type: z.literal(Role.Homeowner) }),
  installerProjectDetailSchema,
])

export type InstallerProjectDetailDto = z.infer<
  typeof installerProjectDetailSchema
>
