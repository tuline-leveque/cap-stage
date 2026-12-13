<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { api, type Offer, type Tracking } from '../api'

interface Result { items: Offer[]; total: number; widening_suggestion: { radius_km: number; total: number } | null }
const CITIES: Record<string, [number, number]> = {
  Nancy: [48.692, 6.184], Metz: [49.119, 6.176], Épinal: [48.173, 6.449],
  Strasbourg: [48.573, 7.752], Lyon: [45.764, 4.836],
}
const empty = { q: '', contract_type: '', duration_min: '', duration_max: '', salary_min: '',
  published_since_days: '', city: '', radius_km: 30, include_incomplete: false, sort: 'date' }
const f = reactive({ ...empty })
const result = ref<Result>()
const tracked = ref<Record<string, string>>({})
const page = ref(1)
const error = ref('')

async function load(p = 1) {
  page.value = p
  error.value = ''
  const { city, radius_km, ...rest } = f
  const params = new URLSearchParams({ page: String(p) })
  for (const [k, v] of Object.entries(rest)) if (v !== '') params.set(k, String(v))
  const point = CITIES[city]
  if (point) {
    params.set('lat', String(point[0]))
    params.set('lon', String(point[1]))
    params.set('radius_km', String(radius_km))
  } else params.set('sort', 'date')
  try {
    result.value = await api<Result>(`/offers?${params}`)
    const list = await api<Tracking[]>('/me/trackings')
    tracked.value = Object.fromEntries(list.map((t) => [t.offer.id, t.status]))
  } catch (e) { error.value = (e as Error).message }
}
async function save(id: string) {
  try {
    await api(`/me/trackings/${id}`, 'PUT', { status: 'saved' })
    tracked.value[id] = 'saved'
  } catch (e) { error.value = (e as Error).message }
}
function reset() { Object.assign(f, empty); load() }
function widen(radius: number) { f.radius_km = radius; load() }
onMounted(() => load())
</script>

<template>
  <form @submit.prevent="load()">
    <div class="row"><input v-model="f.q" :placeholder="$t('keyword')" :aria-label="$t('keyword')" size="30" /><button>{{ $t('search') }}</button></div>
    <div class="layout">
      <details open><summary>{{ $t('filters') }}</summary>
        <label>{{ $t('contract') }}<select v-model="f.contract_type"><option value="">{{ $t('all') }}</option><option v-for="c in ['stage', 'alternance', 'autre']" :key="c" :value="c">{{ $t(c) }}</option></select></label>
        <label>{{ $t('dmin') }}<input v-model="f.duration_min" type="number" min="0" /></label>
        <label>{{ $t('dmax') }}<input v-model="f.duration_max" type="number" min="0" /></label>
        <label>{{ $t('salary') }}<input v-model="f.salary_min" type="number" min="0" /></label>
        <label>{{ $t('since') }}<input v-model="f.published_since_days" type="number" min="1" /></label>
        <label>{{ $t('zone') }}<select v-model="f.city"><option value="">{{ $t('anywhere') }}</option><option v-for="(_, c) in CITIES" :key="c">{{ c }}</option></select></label>
        <label v-if="f.city">{{ $t('radius', { n: f.radius_km }) }}<input v-model.number="f.radius_km" type="range" min="5" max="200" step="5" /></label>
        <label v-if="f.city">{{ $t('sort') }}<select v-model="f.sort"><option value="date">{{ $t('date') }}</option><option value="distance">{{ $t('distance') }}</option></select></label>
        <label class="row"><input v-model="f.include_incomplete" type="checkbox" />{{ $t('incomplete') }}</label>
        <div class="row"><button type="button" @click="reset">{{ $t('reset') }}</button><button>{{ $t('search') }}</button></div>
      </details>
      <section aria-live="polite">
        <p v-if="error" role="alert">{{ $t(`errors.${$te(`errors.${error}`) ? error : 'UNKNOWN'}`) }}</p>
        <p v-if="!result && !error">{{ $t('loading') }}</p>
        <template v-if="result">
          <p>{{ $t('count', { n: result.total }) }}</p>
          <p v-if="result.widening_suggestion"><button type="button" @click="widen(result.widening_suggestion.radius_km)">{{ $t('widen', { r: result.widening_suggestion.radius_km, n: result.widening_suggestion.total }) }}</button></p>
          <p v-if="!result.total">{{ $t('empty') }}</p>
          <article v-for="o in result.items" :key="o.id">
            <h2>{{ o.title ?? $t('missing') }}</h2>
            <p>{{ o.company_name ?? $t('missing') }}, {{ o.city ?? $t('missing') }}<span v-if="o.distance_km != null"> ({{ o.distance_km }} km)</span></p>
            <p>{{ o.contract_type ? $t(o.contract_type) : $t('missing') }}, {{ o.duration_months ? $t('months', { n: o.duration_months }) : $t('missing') }}, {{ o.salary_monthly_min ? $t('pay', { n: o.salary_monthly_min }) : $t('missing') }}</p>
            <div class="row"><RouterLink class="button" :to="`/offres/${o.id}`">{{ $t('detail') }}</RouterLink>
              <span v-if="tracked[o.id]">{{ $t(`status.${tracked[o.id]}`) }}</span>
              <button v-else type="button" @click="save(o.id)">{{ $t('save') }}</button></div>
          </article>
          <div class="row"><button type="button" :disabled="page === 1" @click="load(page - 1)">{{ $t('prev') }}</button><button type="button" :disabled="page * 20 >= result.total" @click="load(page + 1)">{{ $t('next') }}</button></div>
        </template>
      </section>
    </div>
  </form>
</template>
