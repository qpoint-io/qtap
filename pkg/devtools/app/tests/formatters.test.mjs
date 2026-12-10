import assert from 'node:assert/strict'
import test from 'node:test'
import { formatBytes } from '../src/composables/formatters.ts'

test('byte sizes from telemetry stay readable across unit boundaries', () => {
  for (const [bytes, expected] of [
    [undefined, '0 B'], [Infinity, '0 B'], [NaN, '0 B'], [-1, '0 B'],
    [0.5, '0.5 B'], [345, '345 B'], [1024, '1 KB'], [1230, '1.2 KB'],
    [2 ** 40, '1 TB'], [2 ** 50, '1 PB'], [2 ** 60, '1024 PB'],
  ]) {
    assert.equal(formatBytes(bytes), expected, `input: ${bytes}`)
  }
})
