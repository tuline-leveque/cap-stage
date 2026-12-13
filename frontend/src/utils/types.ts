export interface Offer {
  id: string; title: string | null; company_name: string | null; city: string | null
  description: string | null; contract_type: string | null; duration_months: number | null
  salary_monthly_min: number | null; origin_url: string; status: string
  distance_km?: number | null
}
export const STATUSES = ['saved', 'applied', 'interview_scheduled', 'accepted', 'rejected'] as const
export type Status = (typeof STATUSES)[number]
export interface Tracking { offer_id: string; status: Status; notes: string | null; offer: Offer }
export interface SearchResult {
  items: Offer[]; total: number; page_size: number
  widening_suggestion: { radius_km: number; total: number } | null
}
export interface User { id: string; name: string; email: string }
