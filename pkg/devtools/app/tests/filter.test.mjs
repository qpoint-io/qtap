import assert from 'node:assert/strict'
import test from 'node:test'
import { availableOperators, matchesFilter } from '../src/stores/filter.ts'

test('toolbar comparisons ignore case and implement each operator', () => {
  const cases = [
    ['is', 'MY HOST', 'host'],
    ['is not', 'host', 'MY HOST'],
    ['contains', 'Y H', 'port'],
    ['does not contain', 'port', 'Y H'],
    ['starts with', 'MY', 'host'],
    ['does not start with', 'host', 'MY'],
    ['ends with', 'HOST', 'my'],
    ['does not end with', 'my', 'HOST'],
  ]
  assert.deepEqual(new Set(cases.map(([name]) => name)), new Set(availableOperators))
  for (const [operator, accepted, rejected] of cases) {
    const matches = value => matchesFilter('My Host', { key: 'host', operator, value })
    assert.equal(matches(accepted), true, operator)
    assert.equal(matches(rejected), false, operator)
  }
})
