import requests

URL = "http://127.0.0.1:8000/api/itens/"

resposta = requests.get(URL)
print("Status:", resposta.status_code)
dados = resposta.json()
for item in dados["itens"]:
    print(item["id"], "-", item["nome"], "-", item["raridade"], "-", item["efeito"])

novo = {
    "nome": "Item do cliente Python",
    "raridade": 3,
    "descricao": "Item cadastrado pelo cliente.py",
    "efeito": "faz isso e aquilo",
}
resposta = requests.post(URL, json=novo)
print("Status:", resposta.status_code)
print(resposta.json())
