import type { User } from '../utils/types'
import { http } from './http'

// V1 : authentification simulée, le backend renvoie toujours le compte de Léa.
// Connexion, inscription et jeton JWT viendront ici.
export const getCurrentUser = () => http<User>('/me')
