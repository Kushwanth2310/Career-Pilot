
import { apiRequest } from './client'

export const getRecommendations = (candidateId, topK = 10) =>
  apiRequest(`/recommendations/${candidateId}?top_k=${topK}`)
