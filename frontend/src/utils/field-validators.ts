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
