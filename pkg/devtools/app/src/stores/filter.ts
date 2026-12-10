export const availableOperators = [
  'is',
  'is not',
  'contains',
  'starts with',
  'does not start with',
  'does not contain',
  'ends with',
  'does not end with',
] as const

export type Operator = typeof availableOperators[number]

export interface Filter {
  key: string
  operator: Operator
  value: string
}

export function matchesFilter(field: string, filter: Filter): boolean {
  const value = field.toLowerCase()
  const query = filter.value.toLowerCase()
  switch (filter.operator) {
    case 'is': return value === query
    case 'is not': return value !== query
    case 'contains': return value.includes(query)
    case 'does not contain': return !value.includes(query)
    case 'starts with': return value.startsWith(query)
    case 'does not start with': return !value.startsWith(query)
    case 'ends with': return value.endsWith(query)
    case 'does not end with': return !value.endsWith(query)
    default:
      // Ignore unknown operators in stored filters, but require new operators above.
      filter.operator satisfies never
      return true
  }
}
