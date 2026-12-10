import { computed, reactive } from 'vue'
import {
  isIntegerAtLeast,
  isPositiveProduction,
  isQuoteSystemSize,
  isQuoteTotalPrice,
  nonblankCharacter,
} from '../../utils/field-validators'
import type { QuoteTermsRequestDto } from '../dto/quote-terms-request.dto'

export type QuoteField = keyof QuoteTermsRequestDto

function initialDraft(terms?: QuoteTermsRequestDto): Record<QuoteField, string> {
  return {
    system_size_kw: terms?.system_size_kw ?? '',
    total_price: terms?.total_price ?? '',
    panel_manufacturer: terms?.panel_manufacturer ?? '',
    panel_count: terms?.panel_count.toString() ?? '',
    warranty_years: terms?.warranty_years.toString() ?? '',
    estimated_annual_production_kwh:
      terms?.estimated_annual_production_kwh ?? '',
    message: terms?.message ?? '',
  }
}

export function useQuoteTermsForm() {
  const draft = reactive(initialDraft())
  const valid = computed(() => ({
    system_size_kw: isQuoteSystemSize(draft.system_size_kw),
    total_price: isQuoteTotalPrice(draft.total_price),
    panel_manufacturer: nonblankCharacter.test(draft.panel_manufacturer),
    panel_count: isIntegerAtLeast(draft.panel_count, 1),
    warranty_years: isIntegerAtLeast(draft.warranty_years, 0),
    estimated_annual_production_kwh: isPositiveProduction(
      draft.estimated_annual_production_kwh,
    ),
    message: true,
  }))
  const feedback = reactive({
    touched: new Set<QuoteField>(),
    submitted: false,
  })

  function reset(terms: QuoteTermsRequestDto) {
    Object.assign(draft, initialDraft(terms))
    feedback.touched.clear()
    feedback.submitted = false
  }

  function validatedTerms(): QuoteTermsRequestDto | undefined {
    feedback.submitted = true
    if (Object.values(valid.value).includes(false)) return
    return {
      ...draft,
      panel_count: Number(draft.panel_count),
      warranty_years: Number(draft.warranty_years),
    }
  }

  return {
    draft,
    reset,
    validatedTerms,
    touch: (field: QuoteField) => feedback.touched.add(field),
    showError: (field: QuoteField) =>
      (feedback.submitted || feedback.touched.has(field)) && !valid.value[field],
  }
}
