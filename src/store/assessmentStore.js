import { create } from 'zustand'

export const useAssessmentStore = create((set) => ({
  results: null,
  generating: false,
  generateAssessment: async (documentId) => {
    if (!documentId) {
      return
    }

    set((state) => ({
      generating: false,
      results: state.results,
    }))
  },
}))
