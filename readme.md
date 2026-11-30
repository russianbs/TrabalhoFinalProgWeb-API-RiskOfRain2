# API de Itens de Risk of Rain 2

API feita com Django para cadastrar e consultar **itens** do
jogo Risk of Rain 2, com nome, raridade, tipo, descrição e efeito.

## Sobre o tema

**Risk of Rain 2** é um jogo roguelike de ação e sobrevivência em terceira 
desenvolvido pela Hopoo Games. Em cada partida o jogador escolhe um sobrevivente, enfrenta ondas de monstros e vai coletando itens. 

O jogo possui itens e equipamentos, essa API é para o cadastro de itens. 
O cadastro é para os itens das três raridades bases do jogo que serão explicadas abaixo. Os itens são passivos: dão bônus automáticos (mais dano, cura, velocidade etc.) e, na maioria dos casos, o efeito aumenta a cada cópia coletada, o que é chamado de stack.

Cada item tem cinco campos: nome, raridade, tipo, descrição e efeito.

Todos os dados e textos cadastrados no banco de teste/exemplo foram tirados da Wiki do jogo: https://riskofrain2.wiki.gg/wiki/Items. Cadastrei somente 9 itens das dezenas distribuídos entre Comums, Incomums e Lendários.

### Raridades

A raridade é guardada como um número de 1 a 3:

| Valor | Raridade | Cor no jogo | Descrição                                           |
|-------|----------|-------------|-----------------------------------------------------|
| 1     | Comum    | Branco      | Itens mais frequentes, com efeitos simples          |
| 2     | Incomum  | Verde       | Efeitos mais fortes ou mais específicos             |
| 3     | Lendário | Vermelho    | Itens raros, com os efeitos mais impactantes        |

O jogo tem outras categorias (como itens de chefe, lunares, void e os de DLC mais recentes) que não foram incluídas neste trabalho.

### Tipos

O tipo também é guardado como número de 1 a 3, seguindo as categorias da wiki do jogo:

| Valor | Tipo      | Descrição                                      |
|-------|-----------|------------------------------------------------|
| 1     | Dano      | Aumentam ou causam dano                        |
| 2     | Cura      | Recuperam vida ou protegem o jogador           |
| 3     | Utilidade | Movimento, sorte, dinheiro e outros efeitos    |


## Como rodar

Na sua máquina, com o `Python 3.12` ou mais recente instalado (testado com Python 3.14), rode:

```sh
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Depois acesse http://127.0.0.1:8000/

## Admin

Endereço: http://127.0.0.1:8000/admin/

- Usuário: `Admin`
- Senha: `Admin123`

## Dados de teste

Usei a opção do **`db.sqlite3`** pela simplicidade de já estar instalado com o Django. Todos os dados cadastrados no desenvolvimento/teste estão presentes no repositório.

## Rotas da API

| Método | URL                 | Descrição            | Respostas     |
|--------|---------------------|----------------------|---------------|
| GET    | `/api/itens/`       | Lista os itens       | 200, 400      |
| POST   | `/api/itens/`       | Cadastra um item     | 201, 400      |
| GET    | `/api/itens/<id>/`  | Busca um item        | 200, 404      |
| PUT    | `/api/itens/<id>/`  | Altera um item       | 200, 400, 404 |
| DELETE | `/api/itens/<id>/`  | Exclui um item       | 204, 404      |

O `GET /api/itens/` responde 400 apenas quando um filtro tem valor inválido.
Qualquer método diferente dos listados em cada URL responde 405.

### Filtros da listagem

O `GET /api/itens/` aceita os parâmetros abaixo, que podem ser combinados:

| Parâmetro   | Busca                                              | Exemplo                       |
|-------------|----------------------------------------------------|-------------------------------|
| `id`        | item com o id informado                            | `/api/itens/?id=2`            |
| `nome`      | nomes que contêm o texto (sem diferenciar maiúsculas) | `/api/itens/?nome=syringe` |
| `raridade`  | 1, 2 ou 3                                          | `/api/itens/?raridade=3`      |
| `tipo`      | 1, 2 ou 3                                          | `/api/itens/?tipo=1`          |

Exemplo combinado: `/api/itens/?tipo=1&raridade=2&nome=a`

### Campos de um item

| Campo       | Tipo   | Regra                                          |
|-------------|--------|------------------------------------------------|
| `id`        | número | gerado pelo banco, não é enviado               |
| `nome`      | texto  | obrigatório                                    |
| `raridade`  | número | obrigatório, 1 (comum), 2 (incomum) ou 3 (lendário) |
| `tipo`      | número | obrigatório, 1 (dano), 2 (cura) ou 3 (utilidade)    |
| `descricao` | texto  | obrigatório                                    |
| `efeito`    | texto  | obrigatório                                    |

### Regras de validação

Se alguma regra não for cumprida, a API responde **400** com a mensagem em JSON
(por exemplo `{"erro": "O campo raridade deve ser 1, 2 ou 3."}`). Valem no POST e no PUT:

- todos os campos são obrigatórios no POST;
- `raridade` e `tipo` precisam ser números inteiros de 1 a 3;
- no PUT, os campos de texto enviados não podem ficar vazios;
- o corpo da requisição precisa ser um objeto JSON válido.

No PUT, é possível enviar só os campos que vão mudar (por exemplo `{"raridade": 3}`).
Buscar, alterar ou excluir um id que não existe responde **404** com `{"erro": "Item não encontrado."}`.

### Exemplo pelo console do navegador

Abra http://127.0.0.1:8000/admin/ (ou a página inicial), aperte F12, aba Console, e rode:

```js
const resposta = await fetch("/api/itens/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        nome: "Item de teste", raridade: 2, tipo: 1,
        descricao: "Descrição de teste", efeito: "Efeito de teste"
    })
});
const novo = await resposta.json();
console.log(resposta.status, novo);

// altera e exclui o item que acabou de ser criado
await fetch("/api/itens/" + novo.id + "/", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ raridade: 3 })
});

await fetch("/api/itens/" + novo.id + "/", { method: "DELETE" });
```
