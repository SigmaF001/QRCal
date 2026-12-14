import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'
import UploadDropzone from '../components/analyzer/UploadDropzone'
import { makeFile } from '../test/fixtures'

function setup() {
  const onFileSelected = vi.fn()
  const onError = vi.fn()
  render(<UploadDropzone onFileSelected={onFileSelected} onError={onError} />)
  const input = screen.getByLabelText('เลือกไฟล์ภาพ')
  return { onFileSelected, onError, input }
}

test('accepts a jpg', async () => {
  const { onFileSelected, onError, input } = setup()
  const file = makeFile('food.jpg')
  await userEvent.upload(input, file)
  expect(onFileSelected).toHaveBeenCalledWith(file)
  expect(onError).not.toHaveBeenCalled()
})

test('rejects .gif with Thai message', async () => {
  const { onFileSelected, onError, input } = setup()
  await userEvent.upload(input, makeFile('cat.gif', 'image/gif'), { applyAccept: false })
  expect(onError).toHaveBeenCalledWith('รองรับเฉพาะไฟล์ JPG, JPEG และ PNG')
  expect(onFileSelected).not.toHaveBeenCalled()
})

test('rejects files over 10 MB', async () => {
  const { onFileSelected, onError, input } = setup()
  await userEvent.upload(input, makeFile('big.jpg', 'image/jpeg', 11 * 1024 * 1024))
  expect(onError).toHaveBeenCalledWith('ไฟล์มีขนาดเกิน 10 MB')
  expect(onFileSelected).not.toHaveBeenCalled()
})

test('shows supported formats hint', () => {
  setup()
  expect(screen.getByText('รองรับไฟล์ JPG, JPEG, PNG (ขนาดไม่เกิน 10 MB)')).toBeInTheDocument()
})
