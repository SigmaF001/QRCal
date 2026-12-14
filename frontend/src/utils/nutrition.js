export const MACROS = [
  { key: 'protein', field: 'protein_g', label: 'โปรตีน', kcalPerGram: 4, color: 'var(--color-protein)', hex: '#4caf50' },
  { key: 'carbs', field: 'carbs_g', label: 'คาร์โบไฮเดรต', kcalPerGram: 4, color: 'var(--color-carbs)', hex: '#f5c518' },
  { key: 'fat', field: 'fat_g', label: 'ไขมัน', kcalPerGram: 9, color: 'var(--color-fat)', hex: '#f2646b' },
]

/** Share of energy from each macro, in whole percents that sum to 100 (largest remainder). */
export function macroPercentages(values) {
  const energy = MACROS.map((m) => Math.max(0, Number(values[m.field]) || 0) * m.kcalPerGram)
  const total = energy.reduce((a, b) => a + b, 0)
  const result = Object.fromEntries(MACROS.map((m) => [m.key, 0]))
  if (total <= 0) return result

  const exact = energy.map((e) => (e / total) * 100)
  const floors = exact.map(Math.floor)
  let remaining = 100 - floors.reduce((a, b) => a + b, 0)
  const order = exact.map((x, i) => [x - floors[i], i]).sort((a, b) => b[0] - a[0])
  for (const [, i] of order) {
    if (remaining <= 0) break
    floors[i] += 1
    remaining -= 1
  }
  MACROS.forEach((m, i) => {
    result[m.key] = floors[i]
  })
  return result
}

export function formatNumber(n, digits = 1) {
  return (Number(n) || 0).toFixed(digits)
}
