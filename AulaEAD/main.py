from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="API Python", version=1.0)

class ClienteInput(BaseModel):
    nome: str = Field(..., max_length=20)
    atendimento: str = Field(..., max_length=1)

    @validator('atendimento')
    def validar_tipo(cls, v):
        if v.upper() not in ['N', 'P']:
            raise ValueError('Tipo de atendimento deve ser N ou P')
        return v.upper()

class Cliente(ClienteInput):
    posicao: int
    data_chegada: datetime
    atendido: bool = False

fila_atendimento: List[Cliente] = []

#GET /fila
@app.get("/fila", status_code=200)
def listar_fila():
    fila_nao_atendida = [
        {
            "posicao": cliente.posicao,
            "nome": cliente.nome,
            "prioridade": cliente.atendimento,
            "data_chegada": cliente.data_chegada
        } 
        for cliente in fila_atendimento if not cliente.atendido
    ]
    if not fila_nao_atendida:
        return None
    return fila_nao_atendida

#GET /fila/{id}
@app.get("/fila/{id}", status_code=200)
def buscar_cliente(id: int):
    for cliente in fila_atendimento:
        if cliente.posicao == id and not cliente.atendido:
            return {
                "posicao": cliente.posicao,
                "nome": cliente.nome,
                "data_chegada": cliente.data_chegada
            }
    raise HTTPException(status_code=404, detail="Cliente não encontrado nesta posição.")

#POST /fila
@app.post("/fila", status_code=201)
def adicionar_cliente(cliente: ClienteInput):
    atendidos = [c for c in fila_atendimento if c.atendido]
    nao_atendidos = [c for c in fila_atendimento if not c.atendido]

    novo_cliente = Cliente(
        nome=cliente.nome,
        atendimento=cliente.atendimento,
        posicao=0,
        data_chegada=datetime.now(),
        atendido=False
    )

    if novo_cliente.atendimento == 'N':
        nao_atendidos.append(novo_cliente)
    else:
        indice = 0
        prioritario = False

        for i, cliente in enumerate(nao_atendidos):
            if cliente.atendimento == 'P':
                indice = i + 1
                prioritario = True

        if prioritario:
            if indice < len(nao_atendidos) and nao_atendidos[indice].atendimento == 'N':
                indice += 1

        nao_atendidos.insert(indice, novo_cliente)

    fila_atendimento.clear()
    fila_atendimento.extend(atendidos)
    fila_atendimento.extend(nao_atendidos)

    posicao = 1
    for cliente in fila_atendimento:
        if not cliente.atendido:
            cliente.posicao = posicao
            posicao += 1

    return [c for c in fila_atendimento if c.data_chegada == novo_cliente.data_chegada][0]

#PUT /fila
@app.put("/fila", status_code=200)
def atualizar_fila():
    nao_atendidos = [c for c in fila_atendimento if not c.atendido]
    if not nao_atendidos:
        return {"message": "Não há clientes na fila!"}

    for cliente in fila_atendimento:
        if not cliente.atendido:
            if cliente.posicao == 1:
                cliente.posicao = 0
                cliente.atendido = True
            else:
                cliente.posicao -= 1
                
    return {"message": "Fila atualizada com sucesso."}

#DELETE /fila/{id}
@app.delete("/fila/{id}", status_code=200)
def remover_cliente(id: int):
    cliente_removido = None
    indice_remocao = -1

    for i, cliente in enumerate(fila_atendimento):
        if cliente.posicao == id and not cliente.atendido:
            cliente_removido = cliente
            indice_remocao = i
    
    if not cliente_removido:
        raise HTTPException(status_code=404, detail="Cliente não encontrado nesta posição.")

    fila_atendimento.pop(indice_remocao)

    for cliente in fila_atendimento:
        if not cliente.atendido and cliente.posicao > id:
            cliente.posicao -= 1

    return {"message": f"Cliente {cliente_removido.nome} removido."}