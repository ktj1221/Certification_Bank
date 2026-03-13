import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
})

/**
 * @param {File} file
 * @returns {Promise<{id: string}>}
 */
export const uploadContent = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  const response = await api.post('/contents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data
}

/**
 * @param {string} contentId
 * @returns {Promise<{text: string}>}
 */
export const getSummary = async (contentId) => {
  const response = await api.get(`/contents/${contentId}/summary`)
  return response.data
}

/**
 * @param {string} contentId
 * @returns {Promise<Array>}
 */
export const getQuestions = async (contentId) => {
  const response = await api.get(`/contents/${contentId}/questions`)
  return response.data
}

/**
 * @param {string} contentId
 */
export const downloadSummaryPdf = async (contentId) => {
  const response = await api.get(`/contents/${contentId}/summary/pdf`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `summary_${contentId}.pdf`)
  document.body.appendChild(link)
  link.click()
  link.remove()
}

/**
 * @param {string} contentId
 */
export const downloadQuizPdf = async (contentId) => {
  const response = await api.get(`/contents/${contentId}/questions/pdf`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `quiz_${contentId}.pdf`)
  document.body.appendChild(link)
  link.click()
  link.remove()
}
