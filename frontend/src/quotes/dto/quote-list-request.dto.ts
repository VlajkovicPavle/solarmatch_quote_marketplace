import type { QuoteSort } from '../model/quote-sort.model'
import type { QuoteStatus } from '../model/quote-status.model'

export type QuoteListRequestDto = {
  page: number
  size: number
  project_id?: number
  status?: QuoteStatus
  exclude_status?: QuoteStatus
  sort?: QuoteSort
}
