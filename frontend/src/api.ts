export interface Offer {
  id: string; title: string | null; company_name: string | null; city: string | null
  description: string | null; contract_type: string | null; duration_months: number | null
  salary_monthly_min: number | null; origin_url: string; status: string
  published_at: string | null; distance_km?: number | null
}
export interface Tracking { offer_id: string; status: string; notes: string | null; offer: Offer }
export const STATUSES = ['saved', 'applied', 'interview_scheduled', 'accepted', 'rejected']

export async function api<T>(path: string, method = 'GET', body?: object): Promise<T> {
  let res: Response
  try {
    res = await fetch('/api/v1' + path, {
      method, headers: { 'Content-Type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error('NETWORK_ERROR')
  }
  if (res.status === 204) return undefined as T
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new Error(data?.error?.code ?? 'UNKNOWN')
  return data as T
}
