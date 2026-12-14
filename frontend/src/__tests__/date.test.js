import { expect, test } from 'vitest'
import { formatThaiDateTime } from '../utils/date'

test('thai buddhist date in Bangkok time', () => {
  const s = formatThaiDateTime('2026-12-13T13:15:00Z')
  expect(s).toContain('13')
  expect(s).toContain('ธ.ค.')
  expect(s).toContain('2569')
  expect(s).toContain('20:15')
})
