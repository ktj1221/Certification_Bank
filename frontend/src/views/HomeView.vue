<template>
  <div class="home">
    <h1>스마트자격마스터</h1>
    <p>자격증 시험을 빠르고 효율적으로 준비하세요.</p>
    <router-link to="/upload">
      <button class="btn-primary">시작하기</button>
    </router-link>
  </div>
</template>

<script>
export default {
  name: 'HomeView',
}
</script>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  gap: 1.5rem;
}

.btn-primary {
  padding: 0.75rem 2rem;
  background-color: #4f46e5;
  color: white;
  border: none;
  border-radius: 0.5rem;
  font-size: 1rem;
  cursor: pointer;
}

.btn-primary:hover {
  background-color: #4338ca;
}
</style>
