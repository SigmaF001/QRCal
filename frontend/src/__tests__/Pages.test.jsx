import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { expect, test, vi } from 'vitest'
import * as client from '../api/client'
import AboutPage from '../pages/AboutPage'
import HistoryPage from '../pages/HistoryPage'
import { sample } from '../test/fixtures'

vi.mock('../api/client', async (orig) => ({ ...(await orig()), listHistory: vi.fn() }))

test('history page marks values as estimates and shows the disclaimer', async () => {
  client.listHistory.mockResolvedValue([{ ...sample, saved: true }])
  render(
    <MemoryRouter>
      <HistoryPage />
    </MemoryRouter>,
  )
  expect(await screen.findByText('≈ 620 kcal')).toBeInTheDocument()
  expect(screen.getByText(/ไม่ใช่คำแนะนำทางการแพทย์/)).toBeInTheDocument()
})

test('about page describes unsaved-result deletion accurately', () => {
  render(<AboutPage />)
  expect(screen.queryByText(/ภายใน 24 ชั่วโมง/)).not.toBeInTheDocument()
  expect(screen.getByText(/เก่ากว่า 24 ชั่วโมง/)).toBeInTheDocument()
})

test('about page describes the on-server open-source model, not a paid API', () => {
  const { container } = render(<AboutPage />)
  expect(container.textContent).not.toMatch(/Claude|Anthropic|API Key/)
  expect(container.textContent).toMatch(/CLIP/)
})
