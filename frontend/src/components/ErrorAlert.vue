<script setup lang="ts">
defineProps<{ code: string }>()
</script>

<template>
  <div v-if="code" class="alert alert-danger" role="alert">{{ $t(`errors.${$te(`errors.${code}`) ? code : 'UNKNOWN'}`) }}</div>
</template>
