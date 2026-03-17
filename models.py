from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Produto(Base):
    """
    Model SQLAlchemy — representa a tabela 'produtos' no banco.
    Cada instância desta classe = uma linha na tabela.
    """
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(100), nullable=False)
    descricao = Column(String(500), nullable=False)
    preco = Column(Float, nullable=False)
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=True)
    categoria_rel = relationship("Categoria", back_populates="produtos")
    vendedor = Column(String(50), nullable=False)
    criado_em = Column(DateTime, default=datetime.utcnow)


class Categoria(Base):
    __tablename__ = "categorias"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(50), unique=True, nullable=False)
    descricao = Column(String(200), nullable=True)
    produtos = relationship("Produto", back_populates="categoria_rel")