<template>
  <div class="summary">
    <h2>요약 결과</h2>
    <div v-if="isLoading">로딩 중...</div>
    <div v-else-if="summary" class="summary-content">
      <pre>{{ summary.text }}</pre>
      <div class="actions">
        <button class="btn-primary" @click="downloadPdf">PDF 다운로드</button>
        <router-link :to="`/quiz/${contentId}`">
          <button class="btn-secondary">문제 풀기</button>
        </router-link>
      </div>
    </div>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getSummary, downloadSummaryPdf } from '../api/content.js'

export default {
  name: 'SummaryView',
  setup() {
    const route = useRoute()
    const contentId = route.params.id
    const summary = ref(null)
    const isLoading = ref(false)
    const error = ref(null)

    onMounted(async () => {
      isLoading.value = true
      try {
        summary.value = await getSummary(contentId)
      } catch (err) {
        error.value = '요약을 불러오지 못했습니다.'
      } finally {
        isLoading.value = false
      }
    })

    const downloadPdf = async () => {
      try {
        await downloadSummaryPdf(contentId)
      } catch (err) {
        error.value = 'PDF 다운로드에 실패했습니다.'
      }
    }

    return { contentId, summary, isLoading, error, downloadPdf }
  },
}
</script>

<style scoped>
.summary {
  max-width: 800px;
  margin: 4rem auto;
  padding: 0 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.summary-content pre {
  background: #f9fafb;
  padding: 1.5rem;
  border-radius: 0.75rem;
  white-space: pre-wrap;
  line-height: 1.7;
}

.actions {
  display: flex;
  gap: 1rem;
}

.btn-primary {
  padding: 0.75rem 1.5rem;
  background-color: #4f46e5;
  color: white;
  border: none;
  border-radius: 0.5rem;
  cursor: pointer;
}

.btn-secondary {
  padding: 0.75rem 1.5rem;
  background-color: white;
  color: #4f46e5;
  border: 1px solid #4f46e5;
  border-radius: 0.5rem;
  cursor: pointer;
}

.error { color: #dc2626; }
</style>
