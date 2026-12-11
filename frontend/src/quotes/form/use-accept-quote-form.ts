import { useMutation, useQueryClient } from '@tanstack/vue-query'
import { isHTTPError } from 'ky'
import { computed, shallowRef } from 'vue'
import { HTTP_STATUS } from '../../api/http-status'
import { Role } from '../../auth/model/role.model'
import { currentUserQuery } from '../../auth/user.service'
import type { HomeownerProjectListResponseDto } from '../../projects/dto/project-list-response.dto'
import { ProjectStatus } from '../../projects/model/project-status.model'
import {
  homeownerProjectsKey,
  projectDetailKey,
} from '../../projects/projects-query.service'
import type { HomeownerQuoteDto } from '../dto/quote-response.dto'
import { homeownerProjectQuotesKey } from '../quotes-query.service'
import { acceptQuote } from '../quotes.service'

type ReviewedQuote = Pick<
  HomeownerQuoteDto,
  'id' | 'project_id' | 'total_price' | 'revision'
> & { accountId: number }

export function useAcceptQuoteForm(onAccepted: () => void) {
  const client = useQueryClient()
  const reviewed = shallowRef<ReviewedQuote>()

  function currentHomeownerId() {
    const account = client.getQueryData(currentUserQuery.queryKey)
    return account?.type === Role.Homeowner ? account.id : undefined
  }

  function refresh({ accountId, project_id }: ReviewedQuote) {
    const refetchType = currentHomeownerId() === accountId ? 'active' : 'none'
    return Promise.all([
      client.invalidateQueries({
        queryKey: homeownerProjectsKey(accountId),
        refetchType,
      }),
      client.invalidateQueries({
        queryKey: projectDetailKey(Role.Homeowner, accountId, project_id),
        refetchType,
      }),
      client.invalidateQueries({
        queryKey: homeownerProjectQuotesKey(project_id, accountId),
        refetchType,
      }),
    ])
  }

  const mutation = useMutation({
    retry: false,
    networkMode: 'always',
    mutationFn: (quote: ReviewedQuote) =>
      acceptQuote(quote.project_id, quote.id, {
        expected_quote_revision: quote.revision,
      }),
    async onSuccess(response, quote) {
      if (response.status !== HTTP_STATUS.noContent) return
      client.setQueriesData<HomeownerProjectListResponseDto>(
        { queryKey: homeownerProjectsKey(quote.accountId) },
        (page) => {
          if (!page?.items.some((project) => project.id === quote.project_id))
            return undefined
          return {
            ...page,
            items: page.items.map((project) =>
              project.id === quote.project_id
                ? { ...project, status: ProjectStatus.Closed }
                : project,
            ),
          }
        },
      )
      if (currentHomeownerId() === quote.accountId) onAccepted()
      await refresh(quote)
    },
    async onError(error, quote) {
      if (isHTTPError(error) && error.response.status === HTTP_STATUS.conflict)
        await refresh(quote)
    },
  })

  function review({
    id,
    project_id,
    total_price,
    revision,
  }: HomeownerQuoteDto) {
    const accountId = currentHomeownerId()
    if (accountId === undefined || mutation.isPending.value) return
    reviewed.value = { id, project_id, total_price, revision, accountId }
  }

  function confirm() {
    const quote = reviewed.value
    reviewed.value = undefined
    if (!quote || mutation.isPending.value) return
    if (currentHomeownerId() === quote.accountId) mutation.mutate(quote)
  }

  const pendingId = computed(() =>
    mutation.isPending.value ? mutation.variables.value?.id : undefined,
  )
  return { reviewed, review, confirm, pendingId }
}
