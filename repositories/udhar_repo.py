from sqlalchemy.orm import Session
from models.udhar import Udhar
from repositories.base import BaseRepository

class UdharRepository(BaseRepository[Udhar]):
    def __init__(self, db: Session):
        super().__init__(Udhar, db)