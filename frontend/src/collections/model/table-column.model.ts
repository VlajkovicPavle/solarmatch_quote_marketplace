export const SortDirection = {
  Ascending: 'ascending',
  Descending: 'descending',
} as const

export type SortDirection = (typeof SortDirection)[keyof typeof SortDirection]

export interface TableColumn<Row> {
  key: Extract<keyof Row, string>
  label: string
  sortDirection?: SortDirection
}
