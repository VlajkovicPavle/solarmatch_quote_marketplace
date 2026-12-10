import {
  SortDirection,
  type TableColumn,
} from '../collections/model/table-column.model'
import type { DetailRow } from '../details/model/detail-row.model'
import type { QuoteDto } from './dto/quote-response.dto'
import type { QuoteTermsRequestDto } from './dto/quote-terms-request.dto'
import { QuoteSort } from './model/quote-sort.model'

export const editableQuoteFields: (keyof QuoteTermsRequestDto)[] = [
  'system_size_kw',
  'total_price',
  'panel_manufacturer',
  'panel_count',
  'warranty_years',
  'estimated_annual_production_kwh',
  'message',
]

const tableFields: (keyof QuoteDto)[] = [
  'id',
  'project_id',
  'status',
  QuoteSort.TotalPrice,
  QuoteSort.PricePerWatt,
  QuoteSort.WarrantyYears,
]
const detailFields: (keyof QuoteDto)[] = [
  ...tableFields,
  'system_size_kw',
  'estimated_annual_production_kwh',
  'panel_manufacturer',
  'panel_count',
  'message',
]
type Translate = (key: string) => string

export function quoteColumns(
  t: Translate,
  sort?: QuoteSort,
): TableColumn<QuoteDto>[] {
  return tableFields.map((key) => {
    const column: TableColumn<QuoteDto> = {
      key,
      label: t(`quotes.fields.${key}`),
    }
    if (key === sort) {
      column.sortDirection =
        key === QuoteSort.WarrantyYears
          ? SortDirection.Descending
          : SortDirection.Ascending
    }
    return column
  })
}

export function quoteRows(quote: QuoteDto, t: Translate): DetailRow<string>[] {
  const rows: DetailRow<string>[] = detailFields.map((key) => ({
    key,
    label: t(`quotes.fields.${key}`),
    displayValue:
      key === 'status'
        ? t(`quotes.statuses.${quote.status}`)
        : String(quote[key]) || '—',
    fullWidth: key === 'message',
  }))
  if ('revision' in quote) {
    rows.push({
      key: 'revision',
      label: t('quotes.fields.revision'),
      displayValue: String(quote.revision),
    })
  }
  return rows
}
