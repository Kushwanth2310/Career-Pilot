
import { apiRequest } from './client'

export const sendChatMessage = (candidateId, message) =>
  apiRequest(`/assistant/${candidateId}/chat`, {
    method: 'POST',
    body: JSON.stringify({ message }),
  })
