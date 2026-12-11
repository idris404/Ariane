import { API_ENDPOINTS, HTTP_STATUS_UNAUTHORIZED } from '../../constants/api'
import { userSchema, type User } from '../schemas/user'
import { ApiError, apiFetch } from './api'

function isUnauthorized(error: unknown): boolean {
  return error instanceof ApiError && error.status === HTTP_STATUS_UNAUTHORIZED
}

// Return null for an unauthenticated 401; it is a state, not an error.
export async function fetchCurrentUser(): Promise<User | null> {
  try {
    const response = await apiFetch(API_ENDPOINTS.currentUser)
    return userSchema.parse(await response.json())
  } catch (error) {
    if (isUnauthorized(error)) return null
    throw error
  }
}

// A 401 means the server session is gone, so logout has succeeded.
export async function logout(): Promise<void> {
  try {
    await apiFetch(API_ENDPOINTS.logout, { method: 'POST' })
  } catch (error) {
    if (!isUnauthorized(error)) throw error
  }
}
