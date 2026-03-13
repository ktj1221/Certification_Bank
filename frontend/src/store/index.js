import { defineStore } from 'pinia'

export const useContentStore = defineStore('content', {
  state: () => ({
    contents: [],
    currentContent: null,
    isLoading: false,
    error: null,
  }),
  actions: {
    setLoading(isLoading) {
      this.isLoading = isLoading
    },
    setError(error) {
      this.error = error
    },
    setCurrentContent(content) {
      this.currentContent = content
    },
  },
})
