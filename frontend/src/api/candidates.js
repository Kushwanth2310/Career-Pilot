
import { apiRequest } from './client'

export const getCandidates = () =>
  apiRequest('/candidates/')

export const getCandidate = (candidateId) =>
  apiRequest(`/candidates/${candidateId}`)

export const getCandidateProfile = (candidateId) =>
  apiRequest(`/candidates/${candidateId}/profile`)

export const getCandidateResumes = (candidateId) =>
  apiRequest(`/candidates/${candidateId}/resumes`)
