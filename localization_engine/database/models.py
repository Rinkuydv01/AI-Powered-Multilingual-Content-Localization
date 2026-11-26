# localization_engine/database/models.py
"""
SQLAlchemy Database Models for the Multilingual Content Localization Engine.
Supports documents, extracted sections, localization jobs, terminology glossaries,
cultural adaptation suggestions, and quality evaluations.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

class SupportedLanguage(Base):
    __tablename__ = "supported_languages"
    code = Column(String(10), primary_key=True)
    name = Column(String(50), nullable=False)
    native_name = Column(String(50), nullable=False)
    script = Column(String(50), nullable=False)

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(10), nullable=False)  # PDF, DOCX, PPTX, TXT
    file_size = Column(Integer, nullable=False)
    total_sections = Column(Integer, default=0)
    total_words = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    sections = relationship("DocumentSection", back_populates="document", cascade="all, delete-orphan")
    jobs = relationship("LocalizationJob", back_populates="document", cascade="all, delete-orphan")

class DocumentSection(Base):
    __tablename__ = "document_sections"
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    section_index = Column(Integer, nullable=False)
    section_title = Column(String(255), nullable=False)
    section_type = Column(String(50), default="mixed")
    original_text = Column(Text, nullable=False)
    elements_json = Column(Text, nullable=True)  # Full AST structure of section elements

    document = relationship("Document", back_populates="sections")
    translations = relationship("Translation", back_populates="section", cascade="all, delete-orphan")
    suggestions = relationship("AdaptationSuggestion", back_populates="section", cascade="all, delete-orphan")

class TerminologyGlossary(Base):
    __tablename__ = "terminology_glossaries"
    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_domain = Column(String(50), nullable=False, default="general")
    source_term = Column(String(100), nullable=False)
    target_lang = Column(String(10), nullable=False)
    target_term = Column(String(150), nullable=False)
    is_approved = Column(Boolean, default=True)
    definition = Column(Text, nullable=True)
    source_tag = Column(String(50), default="CSTT/NIMI")

class LocalizationJob(Base):
    __tablename__ = "localization_jobs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    source_lang = Column(String(10), default="en")
    target_lang = Column(String(10), nullable=False)
    trade_domain = Column(String(50), default="electrician")
    status = Column(String(30), default="pending")  # pending, translating, reviewed, approved, exported
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    document = relationship("Document", back_populates="jobs")
    translations = relationship("Translation", back_populates="job", cascade="all, delete-orphan")
    evaluation = relationship("QualityEvaluation", back_populates="job", uselist=False, cascade="all, delete-orphan")
    review_feedback = relationship("ReviewFeedback", back_populates="job", uselist=False, cascade="all, delete-orphan")

class Translation(Base):
    __tablename__ = "translations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("localization_jobs.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("document_sections.id"), nullable=False)
    original_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=False)
    edited_text = Column(Text, nullable=True)  # User corrections
    is_approved = Column(Boolean, default=False)
    tcs_score = Column(Float, default=100.0)

    job = relationship("LocalizationJob", back_populates="translations")
    section = relationship("DocumentSection", back_populates="translations")

class AdaptationSuggestion(Base):
    __tablename__ = "adaptation_suggestions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    section_id = Column(Integer, ForeignKey("document_sections.id"), nullable=False)
    target_lang = Column(String(10), nullable=False)
    trigger_phrase = Column(String(200), nullable=False)
    suggested_text = Column(String(300), nullable=False)
    pedagogical_reason = Column(Text, nullable=False)
    is_accepted = Column(Boolean, default=False)

    section = relationship("DocumentSection", back_populates="suggestions")

class QualityEvaluation(Base):
    __tablename__ = "quality_evaluations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("localization_jobs.id"), nullable=False, unique=True)
    bleu_score = Column(Float, default=0.0)
    chrf_score = Column(Float, default=0.0)
    tcs_score = Column(Float, default=0.0)
    readability_score = Column(Float, default=0.0)
    completeness_score = Column(Float, default=100.0)
    evaluation_json = Column(Text, nullable=True)

    job = relationship("LocalizationJob", back_populates="evaluation")

class ReviewFeedback(Base):
    __tablename__ = "review_feedbacks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("localization_jobs.id"), nullable=False, unique=True)
    reviewer_notes = Column(Text, nullable=True)
    approved_at = Column(DateTime, default=datetime.utcnow)
    accepted_suggestions_count = Column(Integer, default=0)

    job = relationship("LocalizationJob", back_populates="review_feedback")

# Database session setup
DB_URL = "sqlite:///./localization_platform.db"
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_models():
    """Initializes tables and seeds initial languages and glossaries"""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        # Seed supported languages
        if session.query(SupportedLanguage).count() == 0:
            langs = [
                SupportedLanguage(code="hi", name="Hindi", native_name="हिन्दी", script="Devanagari"),
                SupportedLanguage(code="pa", name="Punjabi", native_name="ਪੰਜਾਬੀ", script="Gurmukhi"),
                SupportedLanguage(code="mr", name="Marathi", native_name="मराठी", script="Devanagari"),
                SupportedLanguage(code="bn", name="Bengali", native_name="বাংলা", script="Bengali"),
                SupportedLanguage(code="ta", name="Tamil", native_name="தமிழ்", script="Tamil"),
                SupportedLanguage(code="te", name="Telugu", native_name="తెలుగు", script="Telugu")
            ]
            session.add_all(langs)
            session.commit()

        # Seed initial terminology if empty
        if session.query(TerminologyGlossary).count() == 0:
            from localization_engine.database.seed_glossaries import TRADE_GLOSSARIES
            entries = []
            for trade, terms in TRADE_GLOSSARIES.items():
                for term_en, tr_map in terms.items():
                    for lang, term_tr in tr_map.items():
                        entries.append(TerminologyGlossary(
                            trade_domain=trade,
                            source_term=term_en,
                            target_lang=lang,
                            target_term=term_tr,
                            is_approved=True,
                            source_tag="CSTT/NIMI"
                        ))
            session.add_all(entries)
            session.commit()
    finally:
        session.close()
