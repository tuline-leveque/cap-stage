<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import ErrorAlert from '../components/ErrorAlert.vue'
import TrackingItem from '../components/TrackingItem.vue'
import { deleteTracking, getTrackings, saveTracking } from '../services/trackingService'
import { STATUSES, type Status, type Tracking } from '../utils/types'
import { useError } from '../utils/useError'

const list = ref<Tracking[]>([])
const filter = ref<Status | ''>('')
const loaded = ref(false)
const { error, run } = useError()
const shown = computed(() => list.value.filter((t) => !filter.value || t.status === filter.value))
const count = (s: Status) => list.value.filter((t) => t.status === s).length

const refresh = (task?: () => Promise<unknown>) => run(async () => {
  await task?.()
  list.value = await getTrackings()
  loaded.value = true
})
onMounted(() => refresh())
</script>

<template>
  <h1 class="h2 mb-3">{{ $t('trackings') }}</h1>
  <ErrorAlert :code="error" />
  <ul class="nav nav-pills status-tabs mb-3">
    <li class="nav-item"><button class="nav-link" :class="{ active: !filter }" @click="filter = ''">{{ $t('all') }} ({{ list.length }})</button></li>
    <li v-for="s in STATUSES" :key="s" class="nav-item"><button class="nav-link" :class="{ active: filter === s }" @click="filter = s">{{ $t(`status.${s}`) }} ({{ count(s) }})</button></li>
  </ul>
  <div v-if="loaded && !list.length" class="alert alert-secondary">{{ $t('none') }}</div>
  <TrackingItem v-for="t in shown" :key="t.offer_id" :tracking="t"
    @change="(s) => refresh(() => saveTracking(t.offer_id, s))"
    @remove="refresh(() => deleteTracking(t.offer_id))" />
</template>

<style scoped src="../assets/css/trackings.css"></style>
