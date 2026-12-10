import { queryOptions, skipToken } from '@tanstack/vue-query'
import { API_ROUTES } from '../api/api-routes'
import type { UserSummaryResponseDto } from '../auth/dto/user-summary-response.dto'
import { Role } from '../auth/model/role.model'
import type { QuoteListRequestDto } from './dto/quote-list-request.dto'
import type { QuoteDto } from './dto/quote-response.dto'
import { QuoteStatus } from './model/quote-status.model'
import {
  getQuoteAddress,
  listInstallerQuotes,
  listProjectQuotes,
} from './quotes.service'

const quoteFreshnessMs = 60_000

export function installerQuotesKey(accountId: number | undefined) {
  return [API_ROUTES.installerQuotes.path, Role.Installer, accountId]
}

export function homeownerProjectQuotesKey(
  projectId: number | undefined,
  accountId: number | undefined,
) {
  const path =
    projectId === undefined
      ? undefined
      : API_ROUTES.projectQuotes.path(projectId)
  return [path, Role.Homeowner, accountId]
}

export function quotesQuery(
  account: UserSummaryResponseDto | null | undefined,
  request: QuoteListRequestDto,
) {
  const projectId = request.project_id
  const installer = account?.type === Role.Installer
  const prefix = installer
    ? installerQuotesKey(account.id)
    : homeownerProjectQuotesKey(projectId, account?.id)
  return queryOptions({
    queryKey: [...prefix, request],
    queryFn: installer
      ? ({ signal }) => listInstallerQuotes(request, signal)
      : account?.type === Role.Homeowner && projectId !== undefined
        ? ({ signal }) => listProjectQuotes(projectId, request, signal)
        : skipToken,
    staleTime: quoteFreshnessMs,
  })
}

export function quoteAddressQuery(
  account: UserSummaryResponseDto | null | undefined,
  quote: QuoteDto | undefined,
) {
  const id =
    account?.type === Role.Installer && quote?.status === QuoteStatus.Accepted
      ? quote.id
      : undefined
  return queryOptions({
    queryKey: [
      id === undefined ? undefined : API_ROUTES.quoteAddress.path(id),
      account?.type,
      account?.id,
    ],
    queryFn:
      id === undefined
        ? skipToken
        : ({ signal }) => getQuoteAddress(id, signal),
    gcTime: 0,
  })
}
