import { useMutation, useQueryClient } from '@tanstack/vue-query'
import { isHTTPError } from 'ky'
import { computed, onScopeDispose, reactive } from 'vue'
import { API_ROUTES } from '../../api/api-routes'
import { HTTP_STATUS } from '../../api/http-status'
import { Role } from '../../auth/model/role.model'
import { currentUserQuery } from '../../auth/user.service'
import type { QuoteDto } from '../dto/quote-response.dto'
import type { QuoteTermsRequestDto } from '../dto/quote-terms-request.dto'
import { installerQuotesKey } from '../quotes-query.service'
import { editQuote, withdrawQuote } from '../quotes.service'
import { useQuoteTermsForm } from './use-quote-terms-form'

type Change =
  { action: 'edit'; terms: QuoteTermsRequestDto } | { action: 'withdraw' }

export function usePendingQuoteForm(
  quoteId: number,
  projectId: number,
  accountId: number,
  onSaved: (action: Change['action']) => void,
) {
  const form = useQuoteTermsForm()
  const state = reactive({ editing: false, stale: false, saved: false })
  const client = useQueryClient()
  const controller = new AbortController()
  onScopeDispose(() => controller.abort())

  function currentInstaller() {
    const account = client.getQueryData(currentUserQuery.queryKey)
    return account?.id === accountId && account.type === Role.Installer
  }

  function refreshLists() {
    void client.invalidateQueries({
      queryKey: installerQuotesKey(accountId),
      refetchType: currentInstaller() ? 'active' : 'none',
    })
    void client.invalidateQueries({
      queryKey: [API_ROUTES.projectQuotes.path(projectId), Role.Homeowner],
      refetchType: 'none',
    })
  }

  const mutation = useMutation({
    networkMode: 'always',
    mutationFn(change: Change) {
      if (change.action === 'withdraw')
        return withdrawQuote(quoteId, controller.signal)
      return editQuote(quoteId, change.terms, controller.signal)
    },
    onSuccess(_, change) {
      state.saved = true
      refreshLists()
      if (currentInstaller() && !controller.signal.aborted)
        onSaved(change.action)
    },
    onError(error) {
      if (!isHTTPError(error)) return
      const { status } = error.response
      if (status !== HTTP_STATUS.notFound && status !== HTTP_STATUS.conflict)
        return
      state.stale = true
      state.editing = false
      refreshLists()
    },
  })

  const locked = computed(
    () => state.stale || state.saved || mutation.isPending.value,
  )

  function edit(quote: QuoteDto) {
    if (locked.value || !currentInstaller()) return
    form.reset(quote)
    state.editing = true
  }

  function save() {
    if (!state.editing || locked.value || !currentInstaller()) return
    const terms = form.validatedTerms()
    if (terms) mutation.mutate({ action: 'edit', terms })
  }

  function withdraw() {
    if (state.editing || locked.value || !currentInstaller()) return
    mutation.mutate({ action: 'withdraw' })
  }

  return {
    form,
    state,
    locked,
    pending: mutation.isPending,
    edit,
    save,
    withdraw,
  }
}
