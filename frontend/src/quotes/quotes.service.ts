import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import type { AcceptQuoteRequestDto } from './dto/accept-quote-request.dto'
import type { CreateQuoteRequestDto } from './dto/create-quote-request.dto'
import type { QuoteListRequestDto } from './dto/quote-list-request.dto'
import type { QuoteTermsRequestDto } from './dto/quote-terms-request.dto'
import {
  homeownerQuoteListSchema,
  installerQuoteListSchema,
  quoteAddressSchema,
} from './dto/quote-response.dto'

export function listInstallerQuotes(
  { page, size, status, exclude_status, project_id }: QuoteListRequestDto,
  signal: AbortSignal,
) {
  return client
    .get(API_ROUTES.installerQuotes.path, {
      searchParams: {
        page,
        size,
        ...(status && { status }),
        ...(exclude_status && { exclude_status }),
        ...(project_id && { project_id }),
      },
      signal,
    })
    .json(installerQuoteListSchema)
}

export function listProjectQuotes(
  projectId: number,
  { page, size, sort }: QuoteListRequestDto,
  signal: AbortSignal,
) {
  return client
    .get(API_ROUTES.projectQuotes.path(projectId), {
      searchParams: { page, size, ...(sort && { sort }) },
      signal,
    })
    .json(homeownerQuoteListSchema)
}

export function getQuoteAddress(id: number, signal: AbortSignal) {
  return client
    .get(API_ROUTES.quoteAddress.path(id), { signal })
    .json(quoteAddressSchema)
}

export async function createQuote(
  projectId: number,
  draft: CreateQuoteRequestDto,
  signal: AbortSignal,
) {
  await client.post(API_ROUTES.createQuote.path(projectId), {
    json: draft,
    signal,
  })
}

export async function editQuote(
  id: number,
  terms: QuoteTermsRequestDto,
  signal: AbortSignal,
) {
  await client.put(API_ROUTES.editQuote.path(id), { json: terms, signal })
}

export async function withdrawQuote(id: number, signal: AbortSignal) {
  await client.delete(API_ROUTES.withdrawQuote.path(id), { signal })
}

export function acceptQuote(
  projectId: number,
  quoteId: number,
  request: AcceptQuoteRequestDto,
) {
  return client.post(API_ROUTES.acceptQuote.path(projectId, quoteId), {
    json: request,
  })
}
