export const nonblankCharacter = /\S/
export const nonblankPattern = `.*${nonblankCharacter.source}.*`

export function isFiveDigitZip(value: string) {
  return /^[0-9]{5}$/.test(value)
}

export function isNonnegativeWholeCentAmount(value: string) {
  return /^(?:[0-9]+(?:\.[0-9]{0,2}0*)?|\.[0-9]{1,2}0*)$/.test(value)
}

export function isWithinCodePointLimit(value: string, limit: number) {
  return Array.from(value).length <= limit
}

export function isQuoteSystemSize(value: string) {
  if (!/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(value)) return false
  const [whole, fraction = ''] = value.split('.')
  const wholeKw = Number(whole)
  const maxKw = 100
  // Check the fractional digits at 0.001 and 100 kW without rounding.
  if (wholeKw === 0) return /[1-9]/.test(fraction.slice(0, 3))
  if (wholeKw === maxKw) return !/[1-9]/.test(fraction)
  return wholeKw < maxKw
}

export function isQuoteTotalPrice(value: string) {
  const maxTotalPrice = 1_000_000
  if (/^0+(?:\.0*)?[eE][+-]?\d+$/.test(value)) return true
  return isNonnegativeWholeCentAmount(value) && Number(value) <= maxTotalPrice
}

export function isIntegerAtLeast(value: string, minimum: number) {
  const count = Number(value)
  return /^\d+$/.test(value) && Number.isSafeInteger(count) && count >= minimum
}

export function isPositiveProduction(value: string) {
  const productionDecimal = /^(\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/
  const coefficient = productionDecimal.exec(value)?.[1]
  return coefficient !== undefined && /[1-9]/.test(coefficient)
}
