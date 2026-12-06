from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

from sqlalchemy import DateTime, Integer, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from kernelft.domain.models import GalleryItem, GalleryPage, GalleryQuery, ImageFormat


class Base(DeclarativeBase):
    pass


class GalleryRecord(Base):
    __tablename__ = "gallery_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(255), index=True)
    file_path: Mapped[str] = mapped_column(String(2048), unique=True)
    image_format: Mapped[str] = mapped_column(String(8), index=True)
    display_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    checksum: Mapped[str] = mapped_column(String(64), unique=True, index=True)


class SchemaVersion(Base):
    __tablename__ = "schema_version"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    version: Mapped[int] = mapped_column(Integer, default=1)


class GalleryTrash(Base):
    __tablename__ = "gallery_trash"
    item_id: Mapped[str] = mapped_column(String(36), primary_key=True)


class SqlAlchemyGalleryRepository:
    def __init__(self, database_path: Path) -> None:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(
            f"sqlite:///{database_path}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as session:
            if session.get(SchemaVersion, 1) is None:
                session.add(SchemaVersion(id=1, version=1))
                session.commit()

    @staticmethod
    def _item(record: GalleryRecord) -> GalleryItem:
        return GalleryItem(
            id=record.id,
            display_name=record.display_name,
            file_path=Path(record.file_path),
            image_format=ImageFormat(record.image_format),
            display_date=record.display_date,
            created_at=record.created_at,
            updated_at=record.updated_at,
            width=record.width,
            height=record.height,
            checksum=record.checksum,
        )

    def add(self, item: GalleryItem) -> GalleryItem:
        with Session(self.engine) as session:
            session.add(GalleryRecord(
                id=item.id, display_name=item.display_name, file_path=str(item.file_path),
                image_format=item.image_format.value, display_date=item.display_date,
                created_at=item.created_at, updated_at=item.updated_at,
                width=item.width, height=item.height, checksum=item.checksum,
            ))
            session.commit()
        return item

    def get(self, item_id: str) -> GalleryItem | None:
        with Session(self.engine) as session:
            record = session.get(GalleryRecord, item_id)
            return self._item(record) if record else None

    def find_by_checksum(self, checksum: str) -> GalleryItem | None:
        with Session(self.engine) as session:
            record = session.scalar(select(GalleryRecord).where(GalleryRecord.checksum == checksum))
            return self._item(record) if record else None

    def query(self, query: GalleryQuery) -> GalleryPage:
        membership = GalleryRecord.id.in_(select(GalleryTrash.item_id))
        conditions = [membership if query.trashed else ~membership]
        if query.text.strip():
            conditions.append(func.lower(GalleryRecord.display_name).contains(query.text.strip().lower()))
        if query.formats:
            conditions.append(GalleryRecord.image_format.in_([value.value for value in query.formats]))
        if query.date_from:
            conditions.append(GalleryRecord.display_date >= query.date_from)
        if query.date_to:
            conditions.append(GalleryRecord.display_date <= query.date_to)

        with Session(self.engine) as session:
            count_stmt = select(func.count()).select_from(GalleryRecord)
            if conditions:
                count_stmt = count_stmt.where(*conditions)
            total = int(session.scalar(count_stmt) or 0)
            page_size = max(1, query.page_size)
            total_pages = max(1, math.ceil(total / page_size))
            page = min(max(1, query.page), total_pages)
            order = GalleryRecord.display_date.desc() if query.newest_first else GalleryRecord.display_date.asc()
            statement = select(GalleryRecord).order_by(order, GalleryRecord.id)
            if conditions:
                statement = statement.where(*conditions)
            records = session.scalars(
                statement.offset((page - 1) * page_size).limit(page_size)
            ).all()
            return GalleryPage(
                items=tuple(self._item(record) for record in records),
                page=page, page_size=page_size, total_items=total, total_pages=total_pages,
            )

    def update_metadata(
        self, item_id: str, *, display_name: str | None = None,
        display_date=None, image_format: ImageFormat | None = None,
        file_path: Path | None = None, checksum: str | None = None,
    ) -> GalleryItem:
        with Session(self.engine) as session:
            if session.get(GalleryTrash, item_id) is not None:
                raise ValueError("Restore the image before editing it")
            record = session.get(GalleryRecord, item_id)
            if record is None:
                raise KeyError(item_id)
            if display_name is not None:
                record.display_name = display_name
            if display_date is not None:
                record.display_date = display_date
            if image_format is not None:
                record.image_format = image_format.value
            if file_path is not None:
                record.file_path = str(file_path)
            if checksum is not None:
                record.checksum = checksum
            record.updated_at = datetime.now().astimezone()
            session.commit()
            session.refresh(record)
            return self._item(record)

    def is_trashed(self, item_id: str) -> bool:
        with Session(self.engine) as session:
            return session.get(GalleryTrash, item_id) is not None

    def delete_trashed(self, item_id: str) -> None:
        with Session(self.engine) as session:
            record = session.get(GalleryRecord, item_id)
            marker = session.get(GalleryTrash, item_id)
            if record is None:
                raise KeyError(item_id)
            if marker is None:
                raise ValueError("Move the image to trash before deleting it permanently")
            session.delete(marker)
            session.delete(record)
            session.commit()

    def set_trashed(self, item_id: str, trashed: bool) -> GalleryItem:
        with Session(self.engine) as session:
            record = session.get(GalleryRecord, item_id)
            if record is None:
                raise KeyError(item_id)
            marker = session.get(GalleryTrash, item_id)
            if trashed and marker is None:
                session.add(GalleryTrash(item_id=item_id))
            elif not trashed and marker is not None:
                session.delete(marker)
            session.commit()
            return self._item(record)
