"""Liste de référence des codes d'erreur renvoyés par l'API.

Chaque code est une clé de traduction côté frontend (vue-i18n).
"""
from enum import StrEnum


class ErrorCode(StrEnum):
    # Offres
    OFFER_NOT_FOUND = "OFFER_NOT_FOUND"  # offre inexistante ou expirée (404)
    SORT_NOT_SUPPORTED = "SORT_NOT_SUPPORTED"  # tri indisponible (422)
    # Accès
    UNAUTHORIZED = "UNAUTHORIZED"  # aucun utilisateur courant (401)
    FORBIDDEN = "FORBIDDEN"  # route réservée au développement (403)
    # Import
    INGESTION_ALREADY_RUNNING = "INGESTION_ALREADY_RUNNING"  # un import tourne déjà (409)
    # Validation : code global (422)
    VALIDATION_ERROR = "VALIDATION_ERROR"
    # Validation : codes par champ, dans "details"
    VALUE_TOO_LARGE = "VALUE_TOO_LARGE"  # valeur au-dessus du maximum
    VALUE_TOO_SMALL = "VALUE_TOO_SMALL"  # valeur sous le minimum
    INVALID_VALUE = "INVALID_VALUE"  # autre valeur refusée
    # Technique
    HTTP_ERROR = "HTTP_ERROR"  # erreur HTTP du framework, ex. URL inconnue
    CONFLICT = "CONFLICT"  # contrainte de base non respectée (409)
    DATABASE_UNAVAILABLE = "DATABASE_UNAVAILABLE"  # base inaccessible (503)
    INTERNAL_ERROR = "INTERNAL_ERROR"  # erreur imprévue (500)