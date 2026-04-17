import { describe, it, expect, beforeEach } from 'vitest'
import { getToken, setToken, removeToken, getUser, setUser, removeUser, isLoggedIn } from './auth'
import type { User } from '../types'

describe('auth utils', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  describe('token management', () => {
    it('getToken returns null when no token is set', () => {
      expect(getToken()).toBeNull()
    })

    it('setToken and getToken work correctly', () => {
      setToken('abc123')
      expect(getToken()).toBe('abc123')
    })

    it('removeToken clears the token', () => {
      setToken('abc123')
      removeToken()
      expect(getToken()).toBeNull()
    })

    it('setToken overwrites existing token', () => {
      setToken('first')
      setToken('second')
      expect(getToken()).toBe('second')
    })
  })

  describe('user management', () => {
    const mockUser: User = {
      id: 1,
      username: 'testuser',
      email: 'test@example.com',
      role: 'user',
    } as User

    it('getUser returns null when no user is set', () => {
      expect(getUser()).toBeNull()
    })

    it('setUser and getUser work correctly', () => {
      setUser(mockUser)
      expect(getUser()).toEqual(mockUser)
    })

    it('removeUser clears the user', () => {
      setUser(mockUser)
      removeUser()
      expect(getUser()).toBeNull()
    })

    it('getUser returns null for invalid JSON', () => {
      localStorage.setItem('skillsops_user', 'not-json')
      expect(getUser()).toBeNull()
    })
  })

  describe('isLoggedIn', () => {
    it('returns false when no token exists', () => {
      expect(isLoggedIn()).toBe(false)
    })

    it('returns true when token exists', () => {
      setToken('some-token')
      expect(isLoggedIn()).toBe(true)
    })
  })
})
