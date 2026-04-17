import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import LoginPage from './index'

// Mock ahooks useRequest
vi.mock('ahooks', () => ({
  useRequest: vi.fn((_service: unknown, options?: { manual?: boolean }) => {
    void options
    return {
      run: vi.fn(),
      loading: false,
    }
  }),
}))

// Mock auth API
vi.mock('../../api/auth', () => ({
  login: vi.fn(),
}))

// Mock auth utils
vi.mock('../../utils/auth', () => ({
  setToken: vi.fn(),
  setUser: vi.fn(),
}))

// Mock antd message
vi.mock('antd', async () => {
  const actual = await vi.importActual('antd')
  return {
    ...actual,
    message: {
      success: vi.fn(),
      error: vi.fn(),
    },
  }
})

const renderLogin = () => {
  return render(
    <MemoryRouter initialEntries={['/login']}>
      <LoginPage />
    </MemoryRouter>
  )
}

describe('LoginPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders login form with username, password inputs and submit button', () => {
    renderLogin()
    expect(screen.getByPlaceholderText('用户名')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('密码')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /登.*录/ })).toBeInTheDocument()
  })

  it('renders page title', () => {
    renderLogin()
    expect(screen.getByText('SkillsOps 登录')).toBeInTheDocument()
  })

  it('renders register link', () => {
    renderLogin()
    expect(screen.getByText('立即注册')).toBeInTheDocument()
  })

  it('shows validation errors when submitting empty form', async () => {
    const user = userEvent.setup()
    renderLogin()

    const submitBtn = screen.getByRole('button', { name: /登.*录/ })
    await user.click(submitBtn)

    await waitFor(() => {
      expect(screen.getByText('请输入用户名')).toBeInTheDocument()
    })

    await waitFor(() => {
      expect(screen.getByText('请输入密码')).toBeInTheDocument()
    })
  })
})
