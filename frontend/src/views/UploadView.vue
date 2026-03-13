<template>
  <div class="upload">
    <h2>자료 업로드</h2>
    <p>PDF, TXT, DOC 파일을 업로드하면 요약과 문제를 자동 생성합니다.</p>
    <div class="upload-box" @dragover.prevent @drop.prevent="handleDrop">
      <input
        type="file"
        ref="fileInput"
        accept=".pdf,.txt,.doc,.docx"
        @change="handleFileChange"
        hidden
      />
      <button class="btn-upload" @click="$refs.fileInput.click()">
        파일 선택
      </button>
      <p v-if="selectedFile">{{ selectedFile.name }}</p>
      <p v-else>또는 파일을 여기에 드래그하세요</p>
    </div>
    <button class="btn-primary" :disabled="!selectedFile || isLoading" @click="uploadFile">
      {{ isLoading ? '처리 중...' : '업로드 및 생성' }}
    </button>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useContentStore } from '../store/index.js'
import { uploadContent } from '../api/content.js'

export default {
  name: 'UploadView',
  setup() {
    const router = useRouter()
    const store = useContentStore()
    const selectedFile = ref(null)
    const isLoading = ref(false)
    const error = ref(null)

    const handleFileChange = (event) => {
      selectedFile.value = event.target.files[0]
    }

    const handleDrop = (event) => {
      selectedFile.value = event.dataTransfer.files[0]
    }

    const uploadFile = async () => {
      if (!selectedFile.value) return
      isLoading.value = true
      error.value = null
      try {
        const content = await uploadContent(selectedFile.value)
        store.setCurrentContent(content)
        router.push(`/summary/${content.id}`)
      } catch (err) {
        error.value = '업로드에 실패했습니다. 다시 시도해주세요.'
      } finally {
        isLoading.value = false
      }
    }

    return { selectedFile, isLoading, error, handleFileChange, handleDrop, uploadFile }
  },
}
</script>

<style scoped>
.upload {
  max-width: 600px;
  margin: 4rem auto;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 0 1rem;
}

.upload-box {
  border: 2px dashed #d1d5db;
  border-radius: 0.75rem;
  padding: 3rem;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.btn-upload {
  padding: 0.5rem 1.5rem;
  border: 1px solid #4f46e5;
  color: #4f46e5;
  background: white;
  border-radius: 0.5rem;
  cursor: pointer;
}

.btn-primary {
  padding: 0.75rem;
  background-color: #4f46e5;
  color: white;
  border: none;
  border-radius: 0.5rem;
  font-size: 1rem;
  cursor: pointer;
}

.btn-primary:disabled {
  background-color: #a5b4fc;
  cursor: not-allowed;
}

.error {
  color: #dc2626;
}
</style>
