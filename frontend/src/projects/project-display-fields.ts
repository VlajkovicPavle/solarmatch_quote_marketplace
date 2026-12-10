import type { DetailRow } from '../details/model/detail-row.model'
import type {
  HomeownerProjectDto,
  InstallerProjectDto,
} from './dto/project-list-response.dto'

type ProjectField<Key extends string> = { key: Key; label: string }

const identityFields = [
  { key: 'id', label: 'projects.id' },
  { key: 'revision', label: 'projects.revision' },
] satisfies ProjectField<keyof InstallerProjectDto>[]

const siteFields = [
  { key: 'zip_code', label: 'projects.zip' },
  { key: 'state', label: 'projects.state' },
  { key: 'roof_type', label: 'projects.roof' },
  { key: 'average_monthly_electric_bill', label: 'projects.averageBill' },
] satisfies ProjectField<keyof InstallerProjectDto>[]

export const installerFields = [...identityFields, ...siteFields]
export const homeownerFields = [
  ...identityFields,
  { key: 'street_address', label: 'projects.address' },
  ...siteFields,
  { key: 'status', label: 'projects.status' },
  { key: 'note', label: 'projects.note' },
] satisfies ProjectField<keyof HomeownerProjectDto>[]

export function projectDetailRows<Key extends string>(
  project: Record<Key, string | number>,
  fields: ProjectField<Key>[],
  translate: (key: string) => string,
): DetailRow<Key>[] {
  return fields.map(({ key, label }) => ({
    key,
    label: translate(label),
    displayValue: String(project[key]) || '—',
    fullWidth: key === 'note',
  }))
}
