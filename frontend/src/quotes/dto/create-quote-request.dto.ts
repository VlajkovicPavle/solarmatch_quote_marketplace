import type { QuoteTermsRequestDto } from './quote-terms-request.dto'

export type CreateQuoteRequestDto = QuoteTermsRequestDto & {
  expected_project_revision: number
}
