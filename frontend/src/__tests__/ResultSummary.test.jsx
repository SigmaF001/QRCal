import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import ResultSummary from '../components/analyzer/ResultSummary'
import { sample } from '../test/fixtures'

test('labels the portion as a standard reference serving', () => {
  render(<ResultSummary record={sample} />)
  expect(screen.getByText('ปริมาณอ้างอิง (1 ที่มาตรฐาน)')).toBeInTheDocument()
  expect(screen.queryByText(/ไม่ค่อยมั่นใจ/)).not.toBeInTheDocument()
})

test('warns when the model is not confident', () => {
  render(<ResultSummary record={{ ...sample, confidence: 0.38 }} />)
  expect(screen.getByText('AI ไม่ค่อยมั่นใจกับภาพนี้ ผลอาจไม่ถูกต้อง ลองถ่ายให้เห็นอาหารชัดขึ้น')).toBeInTheDocument()
})
