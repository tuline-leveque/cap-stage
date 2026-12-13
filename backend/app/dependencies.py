"""Assemblage des couches (injection de dépendances)."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from .controllers.ingestion_controller import IngestionController
from .controllers.offer_controller import OfferController
from .controllers.tracking_controller import TrackingController
from .controllers.user_controller import UserController
from .database import get_db
from .entities.user import User
from .repositories.ingestion_repository import IngestionRepository
from .repositories.offer_repository import OfferRepository
from .repositories.tracking_repository import TrackingRepository
from .repositories.user_repository import UserRepository
from .search.like_search import LikeSearch
from .services.ingestion_service import IngestionService
from .services.offer_service import OfferService
from .services.tracking_service import TrackingService
from .services.user_service import UserService

Db = Annotated[Session, Depends(get_db)]


def offer_service(db: Session) -> OfferService:
    offers = OfferRepository(db)
    return OfferService(offers, LikeSearch(offers))


def ingestion_service(db: Session) -> IngestionService:
    return IngestionService(IngestionRepository(db), OfferRepository(db))


def offer_controller(db: Db) -> OfferController:
    return OfferController(offer_service(db))


def tracking_controller(db: Db) -> TrackingController:
    return TrackingController(TrackingService(TrackingRepository(db), offer_service(db)))


def user_controller(db: Db) -> UserController:
    return UserController(UserService(UserRepository(db)))


def ingestion_controller(db: Db) -> IngestionController:
    return IngestionController(ingestion_service(db))


def get_current_user(db: Db) -> User:
    return UserService(UserRepository(db)).current()


CurrentUser = Annotated[User, Depends(get_current_user)]
