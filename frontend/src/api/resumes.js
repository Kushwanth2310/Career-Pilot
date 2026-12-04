
import { apiRequest } from './client'

export const uploadResume = (candidateId, file) => {
  const formData = new FormData()
  formData.append('file', file)

  return apiRequest(`/resumes/upload/${candidateId}`, {
    method: 'POST',
    body: formData,
  })
}
