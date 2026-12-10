import { useMutation, useQueryClient } from '@tanstack/vue-query'
import { isHTTPError } from 'ky'
import { computed, onScopeDispose } from 'vue'
import { HTTP_STATUS } from '../api/http-status'
import { currentUserQuery } from '../auth/user.service'
import { homeownerProjectsKey } from './projects-query.service'

export function useProjectMutation<Input>(
  accountId: number,
  write: (input: Input, signal: AbortSignal) => Promise<void>,
  onSaved: () => void,
) {
  const client = useQueryClient()
  const controller = new AbortController()
  onScopeDispose(() => controller.abort())

  function currentAccount() {
    return client.getQueryData(currentUserQuery.queryKey)?.id === accountId
  }

  function refreshList() {
    void client.invalidateQueries({
      queryKey: homeownerProjectsKey(accountId),
      refetchType: currentAccount() ? 'active' : 'none',
    })
  }

  function isConflict(error: Error | null) {
    return isHTTPError(error) && error.response.status === HTTP_STATUS.conflict
  }

  const mutation = useMutation({
    networkMode: 'always',
    mutationFn: (input: Input) => write(input, controller.signal),
    onSuccess: () => {
      refreshList()
      if (currentAccount() && !controller.signal.aborted) onSaved()
    },
    onError: (error) => {
      if (isConflict(error)) refreshList()
    },
  })

  function submit(input: Input) {
    if (mutation.isPending.value || !currentAccount()) return
    mutation.mutate(input)
  }

  return {
    submit,
    reset: mutation.reset,
    pending: mutation.isPending,
    conflict: computed(() => isConflict(mutation.error.value)),
  }
}
