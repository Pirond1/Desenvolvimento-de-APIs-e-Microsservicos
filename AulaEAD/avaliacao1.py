import requests
import json

url = "https://reqres.in/api/users/2"

response = requests.get(url)

if response.status_code == 200:
    dados = response.json()

    dados_usuario = dados.get("data")

    usuario_id = dados_usuario.get("id")
    nome = dados_usuario.get("first_name")
    sobrenome = dados_usuario.get("last_name")
    email = dados_usuario.get("email")

    print("<<Dados do Usuário>>")
    print(f"ID do Usuário: {usuario_id}")
    print(f"Nome Completo: {nome} {sobrenome}")
    print(f"E-mail: {email}")
else:
    print(f"Erro na requisição!")