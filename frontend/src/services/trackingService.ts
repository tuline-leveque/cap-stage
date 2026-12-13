import type { Status, Tracking } from '../utils/types'
import { http } from './http'

export const getTrackings = () => http<Tracking[]>('/me/trackings')
export const saveTracking = (offerId: string, status: Status, notes?: string) =>
  http(`/me/trackings/${offerId}`, 'PUT', { status, notes })
export const deleteTracking = (offerId: string) => http(`/me/trackings/${offerId}`, 'DELETE')
