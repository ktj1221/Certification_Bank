<template>
  <div class="quiz">
    <h2>문제 풀기</h2>
    <div v-if="isLoading">로딩 중...</div>
    <div v-else-if="questions.length > 0">
      <div class="question-card" v-for="(q, idx) in questions" :key="q.id">
        <p class="question-text">{{ idx + 1 }}. {{ q.question }}</p>
        <ul class="choices">
          <li
            v-for="(choice, cIdx) in q.choices"
            :key="cIdx"
            :class="getChoiceClass(idx, cIdx)"
            @click="selectAnswer(idx, cIdx)"
          >
            {{ choice }}
          </li>
        </ul>
        <p v-if="answers[idx] !== undefined" class="feedback">
          {{ answers[idx] === q.answer ? '정답입니다!' : `오답입니다. 정답: ${q.choices[q.answer]}` }}
        </p>
      </div>
      <button class="btn-primary" @click="downloadQuizPdf">PDF 다운로드</button>
    </div>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getQuestions, downloadQuizPdf as downloadPdf } from '../api/content.js'

export default {
  name: 'QuizView',
  setup() {
    const route = useRoute()
    const contentId = route.params.id
    const questions = ref([])
    const answers = ref({})
    const isLoading = ref(false)
    const error = ref(null)

    onMounted(async () => {
      isLoading.value = true
      try {
        questions.value = await getQuestions(contentId)
      } catch (err) {
        error.value = '문제를 불러오지 못했습니다.'
      } finally {
        isLoading.value = false
      }
    })

    const selectAnswer = (questionIdx, choiceIdx) => {
      if (answers.value[questionIdx] !== undefined) return
      answers.value = { ...answers.value, [questionIdx]: choiceIdx }
    }

    const getChoiceClass = (questionIdx, choiceIdx) => {
      const selected = answers.value[questionIdx]
      if (selected === undefined) return 'choice'
      if (choiceIdx === questions.value[questionIdx].answer) return 'choice correct'
      if (choiceIdx === selected) return 'choice wrong'
      return 'choice'
    }

    const downloadQuizPdf = async () => {
      try {
        await downloadPdf(contentId)
      } catch (err) {
        error.value = 'PDF 다운로드에 실패했습니다.'
      }
    }

    return { questions, answers, isLoading, error, selectAnswer, getChoiceClass, downloadQuizPdf }
  },
}
</script>

<style scoped>
.quiz {
  max-width: 800px;
  margin: 4rem auto;
  padding: 0 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.question-card {
  background: #f9fafb;
  padding: 1.5rem;
  border-radius: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.question-text { font-weight: 600; }

.choices { list-style: none; padding: 0; display: flex; flex-direction: column; gap: 0.5rem; }

.choice {
  padding: 0.5rem 1rem;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  cursor: pointer;
}

.choice:hover { background: #ede9fe; }
.choice.correct { background: #d1fae5; border-color: #10b981; }
.choice.wrong { background: #fee2e2; border-color: #ef4444; }

.feedback { font-weight: 500; margin-top: 0.5rem; }

.btn-primary {
  align-self: flex-start;
  padding: 0.75rem 1.5rem;
  background-color: #4f46e5;
  color: white;
  border: none;
  border-radius: 0.5rem;
  cursor: pointer;
}

.error { color: #dc2626; }
</style>
