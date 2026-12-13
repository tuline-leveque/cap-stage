export const CITIES: Record<string, [number, number]> = {
  Nancy: [48.692, 6.184], Metz: [49.119, 6.176], Épinal: [48.173, 6.449],
  Strasbourg: [48.573, 7.752], Lyon: [45.764, 4.836],
}
export const emptyFilters = () => ({
  q: '', contract_type: '', duration_min: '', duration_max: '', salary_min: '',
  published_since_days: '', city: '', radius_km: 30, include_incomplete: false, sort: 'date',
})
export type Filters = ReturnType<typeof emptyFilters>

export function toQuery(filters: Filters, page: number): string {
  const { city, radius_km, ...rest } = filters
  const params = new URLSearchParams({ page: String(page) })
  for (const [key, value] of Object.entries(rest)) if (value !== '') params.set(key, String(value))
  const point = CITIES[city]
  if (point) {
    params.set('lat', String(point[0]))
    params.set('lon', String(point[1]))
    params.set('radius_km', String(radius_km))
  } else params.set('sort', 'date')
  return params.toString()
}
