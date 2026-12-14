import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, expect, test, vi } from 'vitest'
import * as client from '../api/client'
import HomePage from '../pages/HomePage'
import { sample } from '../test/fixtures'

vi.mock('../api/client', async (orig) => ({ ...(await orig()), listHistory: vi.fn() }))

beforeEach(() => vi.clearAllMocks())

test('home shows hero, analyzer, recent history (limit 3) and about card', async () => {
  client.listHistory.mockResolvedValue([{ ...sample, saved: true }])
  render(
    <MemoryRouter>
      <HomePage />
    </MemoryRouter>,
  )
  expect(screen.getByRole('heading', { level: 1, name: /วิเคราะห์โภชนาการอาหารด้วย AI/ })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'วิเคราะห์อาหารจากภาพ' })).toBeInTheDocument()
  expect(screen.getByRole('heading', { name: 'QRCal คืออะไร?' })).toBeInTheDocument()
  expect(await screen.findByText('≈ 620 kcal')).toBeInTheDocument()
  expect(client.listHistory).toHaveBeenCalledWith(3)
})

test('home still renders when history fails to load', async () => {
  client.listHistory.mockRejectedValue(new client.ApiError('ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้ กรุณาลองใหม่อีกครั้ง', { code: 'network' }))
  render(
    <MemoryRouter>
      <HomePage />
    </MemoryRouter>,
  )
  expect(await screen.findByText('ยังไม่มีประวัติการวิเคราะห์')).toBeInTheDocument()
})
