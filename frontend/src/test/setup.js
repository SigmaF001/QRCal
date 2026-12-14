import '@testing-library/jest-dom/vitest'
import { cleanup } from '@testing-library/react'
import { afterEach, vi } from 'vitest'

// jsdom has no <canvas> 2D context, so Chart.js cannot draw; render a stub instead.
vi.mock('react-chartjs-2', () => ({ Doughnut: () => null }))

afterEach(() => cleanup())
