import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import MacroChart from '../components/nutrition/MacroChart'
import NutritionCard from '../components/nutrition/NutritionCard'
import Disclaimer from '../components/nutrition/Disclaimer'
import { formatNumber, macroPercentages } from '../utils/nutrition'
import { sample } from '../test/fixtures'


test('mockup values', () => {
  expect(macroPercentages({ protein_g: 33, carbs_g: 72, fat_g: 22 })).toEqual({ protein: 21, carbs: 47, fat: 32 })
})

test('sums to 100', () => {
  const p = macroPercentages({ protein_g: 10, carbs_g: 10, fat_g: 10 })
  expect(p.protein + p.carbs + p.fat).toBe(100)
})

test('all zero → zeros', () => {
  expect(macroPercentages({ protein_g: 0, carbs_g: 0, fat_g: 0 })).toEqual({ protein: 0, carbs: 0, fat: 0 })
})

test('formatNumber keeps one decimal', () => {
  expect(formatNumber(33)).toBe('33.0')
  expect(formatNumber(620, 0)).toBe('620')
})

test('MacroChart aria-label lists percentages and centre shows kcal', () => {
  render(<MacroChart record={sample} />)
  expect(screen.getByRole('img', { name: 'สัดส่วนสารอาหาร: โปรตีน 21%, คาร์โบไฮเดรต 47%, ไขมัน 32%' })).toBeInTheDocument()
  expect(screen.getByText('620')).toBeInTheDocument()
  expect(screen.getByText('47%')).toBeInTheDocument()
})

test('MacroChart with all-zero macros renders without NaN', () => {
  const { container } = render(<MacroChart record={{ ...sample, calories_kcal: 0, protein_g: 0, carbs_g: 0, fat_g: 0 }} />)
  expect(container.textContent).not.toContain('NaN')
  expect(screen.getAllByText('0%')).toHaveLength(3)
})

test('NutritionCard shows estimated values', () => {
  render(<NutritionCard record={sample} />)
  expect(screen.getByText('(โดยประมาณ)')).toBeInTheDocument()
  expect(screen.getByText('620 kcal')).toBeInTheDocument()
  expect(screen.getByText('33.0 g')).toBeInTheDocument()
  expect(screen.getByText('72.0 g')).toBeInTheDocument()
  expect(screen.getByText('22.0 g')).toBeInTheDocument()
})

test('Disclaimer states limitations', () => {
  render(<Disclaimer />)
  expect(screen.getByText(/ไม่ใช่คำแนะนำทางการแพทย์/)).toBeInTheDocument()
})
