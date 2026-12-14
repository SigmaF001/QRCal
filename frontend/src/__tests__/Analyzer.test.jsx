import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, expect, test, vi } from 'vitest'
import * as client from '../api/client'
import Analyzer from '../components/analyzer/Analyzer'
import { makeFile, sample } from '../test/fixtures'

vi.mock('../api/client', async (orig) => ({
  ...(await orig()),
  analyzeImage: vi.fn(),
  saveAnalysis: vi.fn(),
}))

beforeEach(() => {
  vi.clearAllMocks()
  URL.createObjectURL = vi.fn(() => 'blob:preview')
  URL.revokeObjectURL = vi.fn()
})

async function pickFile() {
  await userEvent.upload(screen.getByLabelText('เลือกไฟล์ภาพ'), makeFile())
}

test('select → preview → analyze → result → save', async () => {
  client.analyzeImage.mockResolvedValue(sample)
  client.saveAnalysis.mockResolvedValue({ ...sample, saved: true })
  const onSaved = vi.fn()
  render(<Analyzer onSaved={onSaved} />)

  await pickFile()
  expect(screen.getByAltText('ภาพอาหารที่เลือก')).toHaveAttribute('src', 'blob:preview')

  await userEvent.click(screen.getByRole('button', { name: 'เริ่มวิเคราะห์' }))
  expect(await screen.findByText('ข้าวกะเพราไก่ไข่ดาว')).toBeInTheDocument()
  expect(screen.getByText('ความมั่นใจ: 95%')).toBeInTheDocument()
  expect(screen.getByText('1 จาน (≈ 400 กรัม)')).toBeInTheDocument()

  await userEvent.click(screen.getByRole('button', { name: 'บันทึกผล' }))
  expect(client.saveAnalysis).toHaveBeenCalledWith(1)
  expect(await screen.findByRole('button', { name: /บันทึกแล้ว/ })).toBeDisabled()
  expect(onSaved).toHaveBeenCalledWith({ ...sample, saved: true })
})

test('shows error alert and keeps preview on failure', async () => {
  client.analyzeImage.mockRejectedValue(
    new client.ApiError('ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร', { code: 'not_food', status: 422 }),
  )
  render(<Analyzer />)
  await pickFile()
  await userEvent.click(screen.getByRole('button', { name: 'เริ่มวิเคราะห์' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร')
  expect(screen.getByAltText('ภาพอาหารที่เลือก')).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'ลองอีกครั้ง' })).toBeEnabled()
})

test('new analysis resets to idle', async () => {
  client.analyzeImage.mockResolvedValue(sample)
  render(<Analyzer />)
  await pickFile()
  await userEvent.click(screen.getByRole('button', { name: 'เริ่มวิเคราะห์' }))
  await screen.findByText('ข้าวกะเพราไก่ไข่ดาว')
  await userEvent.click(screen.getByRole('button', { name: 'วิเคราะห์ภาพใหม่' }))
  expect(screen.queryByText('ข้าวกะเพราไก่ไข่ดาว')).not.toBeInTheDocument()
  expect(screen.queryByAltText('ภาพอาหารที่เลือก')).not.toBeInTheDocument()
  expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:preview')
})

test('a save that finishes after a new photo is picked does not mark the new result saved', async () => {
  let finishSave
  client.saveAnalysis.mockReturnValue(new Promise((r) => (finishSave = r)))
  client.analyzeImage.mockResolvedValueOnce(sample).mockResolvedValueOnce({ ...sample, id: 2, food_name_th: 'ส้มตำไทย' })
  const onSaved = vi.fn()
  render(<Analyzer onSaved={onSaved} />)

  await pickFile()
  await userEvent.click(screen.getByRole('button', { name: 'เริ่มวิเคราะห์' }))
  await screen.findByText('ข้าวกะเพราไก่ไข่ดาว')
  await userEvent.click(screen.getByRole('button', { name: 'บันทึกผล' }))

  await pickFile()
  await act(async () => finishSave({ ...sample, saved: true }))
  expect(onSaved).toHaveBeenCalledWith({ ...sample, saved: true })

  await userEvent.click(screen.getByRole('button', { name: 'เริ่มวิเคราะห์' }))
  await screen.findByText('ส้มตำไทย')
  expect(screen.getByRole('button', { name: 'บันทึกผล' })).toBeEnabled()
})
