import * as matchers from '@testing-library/jest-dom/matchers'
import { expect } from 'vitest'

expect.extend(matchers)

globalThis.ResizeObserver = class {
  observe() {}
  unobserve() {}
  disconnect() {}
}
