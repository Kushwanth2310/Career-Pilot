
import { apiRequest } from './client'

export const getPreferences = (candidateId) =>
  apiRequest(`/candidates/${candidateId}/preferences`)

export const createPreferences = (candidateId, preferences) =>
  apiRequest(`/candidates/${candidateId}/preferences`, {
    method: 'POST',
    body: JSON.stringify(preferences),
  })

export const updatePreferences = (candidateId, preferences) =>
  apiRequest(`/candidates/${candidateId}/preferences`, {
    method: 'PUT',
    body: JSON.stringify(preferences),
  })
