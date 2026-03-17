from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models import Produto, Categoria
from schemas import (
    ProdutoCreate, ProdutoUpdate, ProdutoResponse,
    CategoriaCreate, CategoriaUpdate, CategoriaResponse
)
from datetime import datetime
from typing import List


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CampusTrade API",
    description="Marketplace universitário — Projeto de Cloud IBMEC",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── HEALTH / ROOT ────────────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/")
def root():
    return {
        "aplicacao": "CampusTrade API",
        "versao": "2.0.0",
        "documentacao": "/docs"
    }


# ─── CATEGORIAS ───────────────────────────────────────────────────────────────

@app.get("/categorias", response_model=List[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    """Lista todas as categorias."""
    return db.query(Categoria).all()


@app.post("/categorias", response_model=CategoriaResponse, status_code=201)
def criar_categoria(categoria: CategoriaCreate, db: Session = Depends(get_db)):
    """
    Cria uma nova categoria.
    Rejeita nomes duplicados (unique constraint do model).
    """
    existente = db.query(Categoria).filter(Categoria.nome == categoria.nome).first()
    if existente:
        raise HTTPException(status_code=409, detail="Categoria já existe")

    nova_categoria = Categoria(
        nome=categoria.nome,
        descricao=categoria.descricao
    )
    db.add(nova_categoria)
    db.commit()
    db.refresh(nova_categoria)
    return nova_categoria


# ─── PRODUTOS ─────────────────────────────────────────────────────────────────

@app.get("/produtos", response_model=List[ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):
    """Lista todos os produtos."""
    return db.query(Produto).all()


@app.post("/produtos", response_model=ProdutoResponse, status_code=201)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    """
    Cria um novo produto.
    Se categoria_id for enviado, valida se ela existe.
    """
    if produto.categoria_id:
        categoria = db.query(Categoria).filter(Categoria.id == produto.categoria_id).first()
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")

    novo_produto = Produto(
        titulo=produto.titulo,
        descricao=produto.descricao,
        preco=produto.preco,
        categoria_id=produto.categoria_id,
        vendedor=produto.vendedor
    )
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto


@app.get("/produtos/{produto_id}", response_model=ProdutoResponse)
def buscar_produto(produto_id: int, db: Session = Depends(get_db)):
    """Busca produto por ID."""
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@app.put("/produtos/{produto_id}", response_model=ProdutoResponse)
def atualizar_produto(
    produto_id: int,
    dados: ProdutoUpdate,
    db: Session = Depends(get_db)
):
    """Atualiza apenas os campos enviados."""
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    if dados.categoria_id:
        categoria = db.query(Categoria).filter(Categoria.id == dados.categoria_id).first()
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(produto, campo, valor)

    db.commit()
    db.refresh(produto)
    return produto


@app.delete("/produtos/{produto_id}")
def deletar_produto(produto_id: int, db: Session = Depends(get_db)):
    """Remove um produto do banco."""
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    db.delete(produto)
    db.commit()
    return {"message": "Produto removido com sucesso", "id": produto_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)