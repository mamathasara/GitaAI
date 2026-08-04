from sqlalchemy import Column, DateTime, Integer, String, create_engine, func
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    question = Column(String, nullable=False)
    answer = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def save_message(session_id: str, question: str, answer: str) -> None:
    db = SessionLocal()
    try:
        message = ChatMessage(session_id=session_id, question=question, answer=answer)
        db.add(message)
        db.commit()
    finally:
        db.close()


def get_history(session_id: str) -> list[ChatMessage]:
    db = SessionLocal()
    try:
        return (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at)
            .all()
        )
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("Database tables created (or already existed).")

    save_message("test-session", "What is dharma?", "Dharma refers to one's righteous duty.")
    history = get_history("test-session")

    print(f"History for 'test-session': {len(history)} message(s)")
    for msg in history:
        print(f"[{msg.created_at}] Q: {msg.question}\nA: {msg.answer}\n")
