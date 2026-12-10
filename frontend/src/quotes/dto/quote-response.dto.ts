import * as z from 'zod/mini'
import { QuoteStatus } from '../model/quote-status.model'

const quoteSchema = z.object({
  id: z.int(),
  project_id: z.int(),
  system_size_kw: z.string(),
  total_price: z.string(),
  estimated_annual_production_kwh: z.string(),
  panel_manufacturer: z.string(),
  panel_count: z.int(),
  warranty_years: z.int(),
  message: z.string(),
  status: z.enum(QuoteStatus),
  price_per_watt: z.string(),
})

const homeownerQuoteSchema = z.extend(quoteSchema, { revision: z.int() })
const pageNumber = z.int().check(z.gte(1))
const pageFields = {
  page: pageNumber,
  size: pageNumber,
  next_page: z.nullable(pageNumber),
}

export const installerQuoteListSchema = z.object({
  ...pageFields,
  items: z.array(quoteSchema),
})
export const homeownerQuoteListSchema = z.object({
  ...pageFields,
  items: z.array(homeownerQuoteSchema),
})
export const quoteAddressSchema = z.object({ street_address: z.string() })
export type HomeownerQuoteDto = z.infer<typeof homeownerQuoteSchema>
export type QuoteDto = z.infer<typeof quoteSchema> | HomeownerQuoteDto
