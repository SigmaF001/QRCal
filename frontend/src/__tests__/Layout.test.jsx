import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { expect, test } from 'vitest'
import { AppRoutes } from '../App'

function renderAt(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  )
}

test('sidebar shows 4 nav items and marks current route active', () => {
  renderAt('/history')
  const nav = screen.getByRole('navigation', { name: 'เมนูหลัก' })
  for (const label of ['หน้าแรก', 'วิเคราะห์อาหาร', 'ประวัติการวิเคราะห์', 'เกี่ยวกับ QRCal']) {
    expect(nav.querySelector(`a[aria-label="${label}"]`)).toBeInTheDocument()
  }
  expect(nav.querySelector('a[aria-label="ประวัติการวิเคราะห์"]')).toHaveAttribute('aria-current', 'page')
  expect(nav.querySelector('a[aria-label="หน้าแรก"]')).not.toHaveAttribute('aria-current')
})

test('brand is shown', () => {
  renderAt('/about')
  expect(screen.getAllByText('QRCal').length).toBeGreaterThan(0)
  expect(screen.getAllByText('AI Food Nutrition Analyzer').length).toBeGreaterThan(0)
})
