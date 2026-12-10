import { useMutation, useQueryClient } from '@tanstack/vue-query'
import { isHTTPError } from 'ky'
import { computed, onScopeDispose, ref } from 'vue'
import { API_ROUTES } from '../../api/api-routes'
import { HTTP_STATUS } from '../../api/http-status'
import { Role } from '../../auth/model/role.model'
import { currentUserQuery } from '../../auth/user.service'
import type { CreateQuoteRequestDto } from '../dto/create-quote-request.dto'
import { installerQuotesKey } from '../quotes-query.service'
import { createQuote } from '../quotes.service'
import { useQuoteTermsForm } from './use-quote-terms-form'

export function useCreateQuoteForm(
  projectId: number,
  reviewedRevision: number,
  accountId: number,
  onSaved: () => void,
  onConflict: () => void,
) {
  const client = useQueryClient()
  const controller = new AbortController()
  onScopeDispose(() => controller.abort())
  const form = useQuoteTermsForm()
  const conflict = ref(false)

  function currentInstaller() {
    const account = client.getQueryData(currentUserQuery.queryKey)
    return account?.id === accountId && account.type === Role.Installer
  }

  const mutation = useMutation({
    networkMode: 'always',
    mutationFn: (request: CreateQuoteRequestDto) =>
      createQuote(projectId, request, controller.signal),
    onSuccess() {
      void client.invalidateQueries({
        queryKey: installerQuotesKey(accountId),
        refetchType: currentInstaller() ? 'active' : 'none',
      })
      if (currentInstaller() && !controller.signal.aborted) onSaved()
    },
    onError(error) {
      if (!isHTTPError(error) || error.response.status !== HTTP_STATUS.conflict)
        return
      conflict.value = true
      // Refresh on return to the list, not underneath the open draft.
      void client.invalidateQueries({
        queryKey: [API_ROUTES.projects.path, Role.Installer, accountId],
        refetchType: 'none',
      })
      if (currentInstaller() && !controller.signal.aborted) onConflict()
    },
  })

  function submit() {
    if (mutation.isPending.value || conflict.value || !currentInstaller())
      return
    const terms = form.validatedTerms()
    if (terms)
      mutation.mutate({ ...terms, expected_project_revision: reviewedRevision })
  }

  return {
    form,
    pending: mutation.isPending,
    locked: computed(() => conflict.value || mutation.isPending.value),
    submit,
  }
}
