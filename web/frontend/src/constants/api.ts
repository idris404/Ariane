// Mirrors backend/app/constants/http.py: all business routes are under /api/v1.
// Backend origin comes from environment-specific NEXT_PUBLIC_API_URL (core/env.ts).
export const API_V1_PREFIX = '/api/v1'

// Auth, signature, and consultation paths are relative to API_V1_PREFIX (added by apiFetch).
// Patient paths stay absolute because readJson adds no prefix.
export const API_ENDPOINTS = {
  login: '/auth/login',
  logout: '/auth/logout',
  currentUser: '/users/me',
  signQueue: '/signatures/queue',
  signatures: '/signatures',
  consultQueue: '/consultations/queue',
  patients: `${API_V1_PREFIX}/patients`,
  patient: (id: string) => `${API_V1_PREFIX}/patients/${id}`,
  patientSynthetic: (id: string) => `${API_V1_PREFIX}/patients/${id}/synthetic-patients`,
} as const

export const HTTP_STATUS_UNAUTHORIZED = 401
export const CONTENT_TYPE_HEADER = 'Content-Type'
export const JSON_CONTENT_TYPE = 'application/json'
