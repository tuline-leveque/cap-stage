import type { Offer, SearchResult } from '../utils/types'
import { http } from './http'

export const searchOffers = (query: string) => http<SearchResult>(`/offers?${query}`)
export const getOffer = (id: string) => http<Offer>(`/offers/${id}`)
