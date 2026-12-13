<script setup lang="ts">
import { onMounted, ref } from 'vue'
import ErrorAlert from '../components/ErrorAlert.vue'
import OfferCard from '../components/OfferCard.vue'
import OfferFilters from '../components/OfferFilters.vue'
import { searchOffers } from '../services/offerService'
import { getTrackings, saveTracking } from '../services/trackingService'
import { emptyFilters, toQuery } from '../utils/filters'
import type { SearchResult, Status } from '../utils/types'
import { useError } from '../utils/useError'

const filters = ref(emptyFilters())
const result = ref<SearchResult>()
const tracked = ref<Record<string, Status>>({})
const page = ref(1)
const { error, run } = useError()

const load = (p = 1) => run(async () => {
  page.value = p
  result.value = await searchOffers(toQuery(filters.value, p))
  const list = await getTrackings()
  tracked.value = Object.fromEntries(list.map((t) => [t.offer.id, t.status]))
})
const save = (id: string) => run(async () => {
  await saveTracking(id, 'saved')
  tracked.value[id] = 'saved'
})
function reset() { filters.value = emptyFilters(); load() }
function widen(radius: number) { filters.value.radius_km = radius; load() }
onMounted(() => load())
</script>

<template>
  <form @submit.prevent="load()">
    <div class="input-group input-group-lg mb-4">
      <input v-model="filters.q" class="form-control" :placeholder="$t('keyword')" :aria-label="$t('keyword')" />
      <button class="btn btn-primary">{{ $t('search') }}</button>
    </div>
    <div class="row g-4">
      <aside class="col-lg-3"><OfferFilters v-model="filters" @reset="reset" /></aside>
      <section class="col-lg-9" aria-live="polite">
        <ErrorAlert :code="error" />
        <div v-if="!result && !error" class="spinner-border text-primary" role="status"><span class="visually-hidden">{{ $t('loading') }}</span></div>
        <template v-if="result">
          <p class="result-count">{{ $t('count', { n: result.total }) }}</p>
          <div v-if="result.widening_suggestion" class="alert alert-info">
            <button type="button" class="btn btn-link p-0" @click="widen(result.widening_suggestion.radius_km)">{{ $t('widen', { r: result.widening_suggestion.radius_km, n: result.widening_suggestion.total }) }}</button>
          </div>
          <div v-if="!result.total" class="alert alert-secondary">{{ $t('empty') }}</div>
          <OfferCard v-for="o in result.items" :key="o.id" :offer="o" :status="tracked[o.id]" @save="save(o.id)" />
          <div class="d-flex justify-content-center gap-2">
            <button type="button" class="btn btn-outline-primary" :disabled="page === 1" @click="load(page - 1)">{{ $t('prev') }}</button>
            <button type="button" class="btn btn-outline-primary" :disabled="page * result.page_size >= result.total" @click="load(page + 1)">{{ $t('next') }}</button>
          </div>
        </template>
      </section>
    </div>
  </form>
</template>

<style scoped src="../assets/css/offers.css"></style>
