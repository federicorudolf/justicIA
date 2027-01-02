from sqlalchemy import Column, Date, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Sentence(Base):
    __tablename__ = 'sentences'
    __table_args__ = (UniqueConstraint('source', 'external_id', name='uq_sentences_source_external_id'),)
    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=False)
    # Id del fallo en el sitio de origen. Solo es único dentro de cada fuente
    external_id = Column(String, nullable=False)
    court = Column(String, nullable=False)
    jurisdiction = Column(String, nullable=False)
    decision_date = Column(Date)
    url = Column(String, unique=True, index=True, nullable=False)
    pdf_url = Column(String, unique=True, index=True)
    sentence_title = Column(String)
    full_text = Column(Text)
    summary_text = Column(Text)
    date_created = Column(DateTime, default=datetime.utcnow)
