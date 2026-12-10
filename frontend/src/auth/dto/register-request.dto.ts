import type { Role } from '../model/role.model'

export type RegisterRequestDto = {
  name: string
  surname: string
  email: string
  password: string
} & (
  | { type: Role.Homeowner; company_name?: never }
  | { type: Role.Installer; company_name?: string }
)
