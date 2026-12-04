
import { apiRequest } from './client'

export const getJobs = (limit = 20, offset = 0) =>
  apiRequest(`/jobs/?limit=${limit}&offset=${offset}`)

export const searchJobs = (filters = {}) => {
  const params = new URLSearchParams()

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.append(key, value)
    }
  })

  return apiRequest(`/jobs/search?${params.toString()}`)
}

export const getJob = (jobId) =>
  apiRequest(`/jobs/${jobId}`)
