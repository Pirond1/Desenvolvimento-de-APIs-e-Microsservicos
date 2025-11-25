from fastapi import FastAPI

app = FastAPI()

@app.get("/rota")
def rota_padrao():
    return {"mensagem": "Olá, sou o Gustavo!"}