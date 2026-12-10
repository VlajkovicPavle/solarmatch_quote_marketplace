import { useQuery } from '@tanstack/vue-query'
import { computed, reactive, toRef, watch } from 'vue'
import {
  DEFAULT_PAGE_SIZE,
  FIRST_PAGE,
} from '../collections/pagination-defaults'
import { statesQuery } from './states-query.service'

const searchDelayMs = 250

export function useStatePicker() {
  const picker = reactive({
    open: false,
    input: '',
    search: '',
    page: FIRST_PAGE,
  })
  const waitingForSearch = computed(() => picker.input !== picker.search)
  watch(
    () => picker.input,
    (text, _, onCleanup) => {
      if (text === picker.search) return
      const timer = window.setTimeout(() => {
        picker.page = FIRST_PAGE
        picker.search = text
      }, searchDelayMs)
      onCleanup(() => window.clearTimeout(timer))
    },
  )
  const states = useQuery(
    computed(() => ({
      ...statesQuery({
        page: picker.page,
        size: DEFAULT_PAGE_SIZE,
        ...(picker.search && { search: picker.search }),
      }),
      enabled: picker.open && !waitingForSearch.value,
    })),
  )
  const options = computed(() =>
    (states.data.value?.items ?? []).map(({ code, name }) => ({
      value: code,
      label: name,
    })),
  )
  const pagination = computed(() => {
    const data = states.data.value
    if (waitingForSearch.value || !data) return
    if (picker.page === FIRST_PAGE && data.next_page === null) return
    return { page: picker.page, nextPage: data.next_page }
  })

  function setOpen(open: boolean) {
    picker.open = open
    if (open) return
    picker.input = ''
    picker.search = ''
    picker.page = FIRST_PAGE
  }

  function search(text: string) {
    picker.input = text.trim().toLowerCase()
  }

  function setPage(page: number) {
    picker.page = page
  }

  return reactive({
    open: toRef(() => picker.open),
    options,
    busy: computed(() => waitingForSearch.value || states.isPending.value),
    failed: states.isError,
    showRetry: computed(() => !waitingForSearch.value && states.isError.value),
    fetching: states.isFetching,
    pagination,
    setOpen,
    search,
    setPage,
    retry: () => states.refetch(),
  })
}
