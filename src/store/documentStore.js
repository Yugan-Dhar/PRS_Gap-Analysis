import axios from 'axios'
import { create } from 'zustand'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || ''

export const useDocumentStore = create((set) => ({
  uploading: false,
  uploadError: '',
  validationError: '',
  documentDetails: null,
  clearErrors: () => set({ uploadError: '', validationError: '' }),
  setValidationError: (message) =>
    set({ validationError: message, uploadError: '' }),
  uploadDocument: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    set({ uploading: true, uploadError: '', validationError: '' })

    try {
      const response = await axios.post(`${apiBaseUrl}/api/upload`, formData)

      set({
        documentDetails: response.data,
      })
    } catch (error) {
      const message =
        error.response?.data?.detail || 'Upload failed. Is the backend running?'

      set({ uploadError: message })
    } finally {
      set({ uploading: false })
    }
  },
}))
