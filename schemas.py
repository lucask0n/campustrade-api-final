from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CategoriaCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=50)
    descricao: Optional[str] = Field(None, max_length=200)

class CategoriaResponse(BaseModel):
    id: int
    nome: str
    descricao: Optional[str]
    class Config:
        from_attributes = True


class ProdutoCreate(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=100)
    descricao: str = Field(..., min_length=10, max_length=500)
    preco: float = Field(..., gt=0, le=50000)
    categoria_id: Optional[int] = Field(None, description="ID da categoria")
    vendedor: str = Field(..., min_length=2, max_length=50)

class ProdutoUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=3, max_length=100)
    descricao: Optional[str] = Field(None, min_length=10, max_length=500)
    preco: Optional[float] = Field(None, gt=0, le=50000)
    categoria_id: Optional[int] = None
    vendedor: Optional[str] = Field(None, min_length=2, max_length=50)

class ProdutoResponse(BaseModel):
    id: int
    titulo: str
    descricao: str
    preco: float
    categoria_id: Optional[int]
    vendedor: str
    criado_em: datetime
    categoria_rel: Optional[CategoriaResponse] = None
    class Config:
        from_attributes = True
