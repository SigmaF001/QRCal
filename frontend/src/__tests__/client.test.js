import { afterEach, expect, test, vi } from 'vitest'
import { analyzeImage, deleteAnalysis, listHistory, saveAnalysis } from '../api/client'
import { makeFile, sample } from '../test/fixtures'

function mockFetch(status, body) {
  globalThis.fetch = vi.fn().mockResolvedValue(
    new Response(body === undefined ? null : JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
}

afterEach(() => vi.restoreAllMocks())

test('analyzeImage posts multipart and returns the record', async () => {
  mockFetch(201, sample)
  await expect(analyzeImage(makeFile())).resolves.toEqual(sample)
  const [url, init] = fetch.mock.calls[0]
  expect(url).toBe('/api/analyze')
  expect(init.method).toBe('POST')
  expect(init.body.get('file')).toBeInstanceOf(File)
})

test('analyzeImage throws ApiError with Thai message from detail', async () => {
  mockFetch(422, { detail: { code: 'not_food', message: 'ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร' } })
  await expect(analyzeImage(makeFile())).rejects.toMatchObject({
    code: 'not_food',
    status: 422,
    message: 'ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร',
  })
})

test("network failure → code 'network'", async () => {
  globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'))
  await expect(listHistory()).rejects.toMatchObject({
    code: 'network',
    message: 'ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้ กรุณาลองใหม่อีกครั้ง',
  })
})

test('non-JSON error body (proxy down) → network message', async () => {
  globalThis.fetch = vi.fn().mockResolvedValue(new Response('Bad Gateway', { status: 502 }))
  await expect(saveAnalysis(1)).rejects.toMatchObject({ status: 502, code: 'network' })
})

test('listHistory passes limit; deleteAnalysis handles 204', async () => {
  mockFetch(200, [sample])
  await expect(listHistory(3)).resolves.toEqual([sample])
  expect(fetch.mock.calls[0][0]).toBe('/api/history?limit=3')
  mockFetch(204)
  await expect(deleteAnalysis(1)).resolves.toBeUndefined()
  expect(fetch.mock.calls[0][1].method).toBe('DELETE')
})
