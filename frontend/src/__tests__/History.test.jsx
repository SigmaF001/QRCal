import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { expect, test, vi } from 'vitest'
import HistoryList from '../components/history/HistoryList'
import RecentHistory from '../components/history/RecentHistory'
import { sample } from '../test/fixtures'

const items = [
  { ...sample, id: 1, saved: true },
  { ...sample, id: 2, saved: true, food_name_th: 'ส้มตำไทย', calories_kcal: 180 },
]

const wrap = (ui) => render(<MemoryRouter>{ui}</MemoryRouter>)

test('recent history lists items with kcal and links to detail', () => {
  wrap(<RecentHistory items={items} />)
  expect(screen.getByText('ประวัติล่าสุด')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /ดูทั้งหมด/ })).toHaveAttribute('href', '/history')
  expect(screen.getByText('≈ 180 kcal')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /ส้มตำไทย/ })).toHaveAttribute('href', '/history/2')
})

test('empty state text', () => {
  wrap(<RecentHistory items={[]} />)
  expect(screen.getByText('ยังไม่มีประวัติการวิเคราะห์')).toBeInTheDocument()
})

test('delete asks for inline confirm then calls onDelete', async () => {
  const onDelete = vi.fn().mockResolvedValue()
  const confirmSpy = vi.spyOn(window, 'confirm')
  wrap(<HistoryList items={items} onDelete={onDelete} />)
  const row = screen.getByText('ส้มตำไทย').closest('li')
  await userEvent.click(within(row).getByRole('button', { name: 'ตัวเลือกเพิ่มเติม' }))
  await userEvent.click(within(row).getByRole('menuitem', { name: 'ลบ' }))
  expect(within(row).getByText('ยืนยันการลบ?')).toBeInTheDocument()
  expect(onDelete).not.toHaveBeenCalled()
  await userEvent.click(within(row).getByRole('button', { name: 'ลบรายการนี้' }))
  expect(onDelete).toHaveBeenCalledWith(2)
  expect(confirmSpy).not.toHaveBeenCalled()
})

test('cancel keeps the item', async () => {
  const onDelete = vi.fn()
  wrap(<HistoryList items={items} onDelete={onDelete} />)
  const row = screen.getByText('ส้มตำไทย').closest('li')
  await userEvent.click(within(row).getByRole('button', { name: 'ตัวเลือกเพิ่มเติม' }))
  await userEvent.click(within(row).getByRole('menuitem', { name: 'ลบ' }))
  await userEvent.click(within(row).getByRole('button', { name: 'ยกเลิก' }))
  expect(within(row).queryByText('ยืนยันการลบ?')).not.toBeInTheDocument()
  expect(onDelete).not.toHaveBeenCalled()
})

test('history list empty state', () => {
  wrap(<HistoryList items={[]} onDelete={vi.fn()} />)
  expect(screen.getByText('ยังไม่มีประวัติการวิเคราะห์')).toBeInTheDocument()
})
