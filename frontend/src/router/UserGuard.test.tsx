import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Routes, Route } from 'react-router-dom'
import UserGuard from './UserGuard'

// Mock auth utils
vi.mock('../utils/auth', () => ({
  getToken: vi.fn(),
}))

import { getToken } from '../utils/auth'

const mockedGetToken = vi.mocked(getToken)

const renderWithRouter = (initialEntries: string[] = ['/protected']) => {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <Routes>
        <Route element={<UserGuard />}>
          <Route path="/protected" element={<div>Protected Content</div>} />
        </Route>
        <Route path="/login" element={<div>Login Page</div>} />
      </Routes>
    </MemoryRouter>
  )
}

describe('UserGuard', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders child route when token exists', () => {
    mockedGetToken.mockReturnValue('valid-token')
    renderWithRouter()
    expect(screen.getByText('Protected Content')).toBeInTheDocument()
  })

  it('redirects to /login when no token', () => {
    mockedGetToken.mockReturnValue(null)
    renderWithRouter()
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument()
    expect(screen.getByText('Login Page')).toBeInTheDocument()
  })
})
