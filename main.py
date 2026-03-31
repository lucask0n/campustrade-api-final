from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models import Produto, Categoria
from schemas import (
    ProdutoCreate, ProdutoUpdate, ProdutoResponse,
    CategoriaCreate, CategoriaResponse
)
from datetime import datetime
import os
from typing import List

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CampusTrade API",
    description="Marketplace universitário — Projeto de Cloud IBMEC",
    version="3.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/")
def root():
    return {"aplicacao": "CampusTrade API", "versao": "3.0.0", "documentacao": "/docs"}

# --- Categorias ---

@app.get("/categorias", response_model=List[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(Categoria).all()

@app.post("/categorias", response_model=CategoriaResponse, status_code=201)
def criar_categoria(categoria: CategoriaCreate, db: Session = Depends(get_db)):
    existente = db.query(Categoria).filter(Categoria.nome == categoria.nome).first()
    if existente:
        raise HTTPException(status_code=400, detail="Categoria já existe")
    nova = Categoria(nome=categoria.nome, descricao=categoria.descricao)
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova

# --- Produtos ---

@app.get("/produtos", response_model=List[ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(Produto).all()

@app.post("/produtos", response_model=ProdutoResponse, status_code=201)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    if produto.categoria_id:
        cat = db.query(Categoria).filter(Categoria.id == produto.categoria_id).first()
        if not cat:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")
    novo = Produto(
        titulo=produto.titulo, descricao=produto.descricao,
        preco=produto.preco, categoria_id=produto.categoria_id,
        vendedor=produto.vendedor
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo

@app.get("/produtos/{produto_id}", response_model=ProdutoResponse)
def buscar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto

@app.put("/produtos/{produto_id}", response_model=ProdutoResponse)
def atualizar_produto(produto_id: int, dados: ProdutoUpdate, db: Session = Depends(get_db)):
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    dados_dict = dados.model_dump(exclude_unset=True)
    if "categoria_id" in dados_dict and dados_dict["categoria_id"]:
        cat = db.query(Categoria).filter(Categoria.id == dados_dict["categoria_id"]).first()
        if not cat:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")
    for campo, valor in dados_dict.items():
        setattr(produto, campo, valor)
    db.commit()
    db.refresh(produto)
    return produto

@app.delete("/produtos/{produto_id}")
def deletar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(produto)
    db.commit()
    return {"message": "Produto removido com sucesso", "id": produto_id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# --- Servir o frontend React (arquivos estáticos) ---
# DEVE ficar DEPOIS de todos os endpoints da API

frontend_dir = os.path.join(os.path.dirname(__file__), "static")

if os.path.isdir(frontend_dir):
    app.mount(
        "/assets",
        StaticFiles(directory=os.path.join(frontend_dir, "assets")),
        name="static-assets"
    )

    @app.get("/{path:path}")
    async def serve_frontend(path: str):
        """Serve o frontend React. Rotas da API têm prioridade."""
        file_path = os.path.join(frontend_dir, path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dir, "index.html"))
