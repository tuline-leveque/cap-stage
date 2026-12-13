<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getCurrentUser } from '../services/authService'

const name = ref('')
const open = ref(false)
onMounted(async () => {
  name.value = (await getCurrentUser().catch(() => null))?.name ?? ''
})
</script>

<template>
  <nav class="navbar navbar-expand-md navbar-dark bg-primary">
    <div class="container">
      <RouterLink class="navbar-brand fw-bold" to="/">Cap Stage</RouterLink>
      <button class="navbar-toggler" type="button" :aria-label="$t('menu')" :aria-expanded="open" @click="open = !open"><span class="navbar-toggler-icon" /></button>
      <div class="collapse navbar-collapse" :class="{ show: open }">
        <div class="navbar-nav me-auto" @click="open = false">
          <RouterLink class="nav-link" active-class="active" to="/">{{ $t('offers') }}</RouterLink>
          <RouterLink class="nav-link" active-class="active" to="/suivis">{{ $t('trackings') }}</RouterLink>
        </div>
        <span class="navbar-text">{{ name }}</span>
      </div>
    </div>
  </nav>
</template>
