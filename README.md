# API de Lendas de Brawlhalla

API feita com Django (sem bibliotecas extras) para cadastrar as **lendas** (personagens) do Brawlhalla,
com as suas duas **armas** e os quatro atributos (força, destreza, defesa e velocidade).
A página inicial (`/`) consome a API com `fetch` e permite listar, cadastrar, desbloquear/bloquear
e excluir lendas sem recarregar a página.

## Como utilizar

Na sua máquina, com o `Python 3.12` ou mais recente instalado, rode:

```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Depois acesse http://127.0.0.1:8000/

### Utilizando Nix Flakes

Também é possível obter as dependências através do `Nix`. Para isso, entre no diretório da API e rode:

```sh
nix develop
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

O `nix develop` já cria e ativa o ambiente virtual (`.venv`). Com o `direnv` instalado, rode `direnv allow` uma vez e o ambiente passa a ativar sozinho ao entrar na pasta.

## Admin

Endereço: http://127.0.0.1:8000/admin/

- Usuário: `admin`
- Senha: `admin123*`

## Dados de teste

Usei a opção do **`db.sqlite3`**: o banco vai junto no repositório, já com o usuário admin e
as lendas de teste cadastradas.

## Rotas da API

| Método | URL                 | Descrição            | Respostas     |
|--------|---------------------|----------------------|---------------|
| GET    | `/api/lendas/`      | Lista as lendas      | 200           |
| POST   | `/api/lendas/`      | Cadastra uma lenda   | 201, 400      |
| GET    | `/api/lendas/<id>/` | Busca uma lenda      | 200, 404      |
| PUT    | `/api/lendas/<id>/` | Altera uma lenda     | 200, 400, 404 |
| DELETE | `/api/lendas/<id>/` | Exclui uma lenda     | 204, 404      |

### Campos de uma lenda

| Campo          | Tipo             | Regra                                   |
|----------------|------------------|-----------------------------------------|
| `nome`         | texto            | obrigatório, não pode repetir           |
| `arma1`        | texto            | obrigatório, uma das armas da lista     |
| `arma2`        | texto            | obrigatório, uma das armas da lista     |
| `forca`        | número           | obrigatório, inteiro de 2 a 9           |
| `destreza`     | número           | obrigatório, inteiro de 2 a 9           |
| `defesa`       | número           | obrigatório, inteiro de 2 a 9           |
| `velocidade`   | número           | obrigatório, inteiro de 2 a 9           |
| `desbloqueado` | verdadeiro/falso | opcional, padrão `false`                |

Armas aceitas: Espada, Martelo, Pistolas, Lança, Lança-foguetes, Katars, Machado, Arco,
Luvas, Foice, Canhão, Orbe, Espadão, Chakram e Botas.

### Regras de validação

Se alguma regra não for cumprida, a API responde **400** com a mensagem em JSON
(por exemplo `{"erro": "As duas armas devem ser diferentes"}`). Valem no POST e no PUT:

- todos os campos, menos `desbloqueado`, são obrigatórios no POST;
- `arma1` e `arma2` precisam estar na lista de armas e ser **diferentes** entre si;
- cada atributo (`forca`, `destreza`, `defesa`, `velocidade`) é um inteiro de **2 a 9**;
- a **soma** dos quatro atributos precisa ser exatamente **22**;
- não pode existir outra lenda com o mesmo **nome** (sem diferenciar maiúsculas);
- o corpo da requisição precisa ser um JSON válido.

No PUT, é possível enviar só os campos que vão mudar (por exemplo `{"desbloqueado": true}`);
as regras são conferidas com os valores finais da lenda.

### Exemplo pelo console do navegador

```js
const resposta = await fetch("/api/lendas/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        nome: "Ada", arma1: "Pistolas", arma2: "Lança",
        forca: 6, destreza: 7, defesa: 3, velocidade: 6
    })
});
const nova = await resposta.json();
console.log(resposta.status, nova);

// altera e exclui a lenda que acabou de ser criada
await fetch("/api/lendas/" + nova.id + "/", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ desbloqueado: true })
});

await fetch("/api/lendas/" + nova.id + "/", { method: "DELETE" });
```
