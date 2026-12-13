<script setup lang="ts">
import { ref } from 'vue'
import { CITIES, type Filters } from '../utils/filters'

const filters = defineModel<Filters>({ required: true })
defineEmits<{ reset: [] }>()
const open = ref(false)
const numbers = [
  ['duration_min', 'dmin'], ['duration_max', 'dmax'],
  ['salary_min', 'salary'], ['published_since_days', 'since'],
] as const
</script>

<template>
  <button type="button" class="btn btn-outline-primary w-100 mb-3 d-lg-none" :aria-expanded="open" @click="open = !open">{{ $t('showFilters') }}</button>
  <div class="card card-body d-lg-block" :class="{ 'd-none': !open }">
    <h2 class="h5">{{ $t('filters') }}</h2>
    <label class="form-label">{{ $t('contract') }}
      <select v-model="filters.contract_type" class="form-select">
        <option value="">{{ $t('all') }}</option>
        <option v-for="c in ['stage', 'alternance', 'autre']" :key="c" :value="c">{{ $t(c) }}</option>
      </select>
    </label>
    <label v-for="[key, text] in numbers" :key="key" class="form-label">{{ $t(text) }}
      <input v-model="filters[key]" type="number" min="0" class="form-control" />
    </label>
    <label class="form-label">{{ $t('zone') }}
      <select v-model="filters.city" class="form-select">
        <option value="">{{ $t('anywhere') }}</option>
        <option v-for="(_, city) in CITIES" :key="city">{{ city }}</option>
      </select>
    </label>
    <template v-if="filters.city">
      <label class="form-label">{{ $t('radius', { n: filters.radius_km }) }}
        <input v-model.number="filters.radius_km" type="range" min="5" max="200" step="5" class="form-range" />
      </label>
      <label class="form-label">{{ $t('sort') }}
        <select v-model="filters.sort" class="form-select">
          <option value="date">{{ $t('date') }}</option>
          <option value="distance">{{ $t('distance') }}</option>
        </select>
      </label>
    </template>
    <label class="form-check mb-3"><input v-model="filters.include_incomplete" type="checkbox" class="form-check-input" />{{ $t('incomplete') }}</label>
    <div class="d-flex gap-2">
      <button type="button" class="btn btn-outline-secondary" @click="$emit('reset')">{{ $t('reset') }}</button>
      <button type="submit" class="btn btn-primary">{{ $t('search') }}</button>
    </div>
  </div>
</template>
