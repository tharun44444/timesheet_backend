from sqlalchemy import Boolean, Column
from sqlalchemy.orm import declared_attr, Session


class SoftDeleteMixin:
    __allow_unmapped__ = True   

    is_active = Column(Boolean, default=True, nullable=False)

    @declared_attr
    def __mapper_args__(cls):
        return {"eager_defaults": True}

    def soft_delete(self, db: Session, commit: bool = True):
        self.is_active = False
        db.add(self)
        if commit:
            db.commit()

    def restore(self, db: Session, commit: bool = True):
        self.is_active = True
        db.add(self)
        if commit:
            db.commit()
