from flask import Flask, render_template, request
import requests

app = Flask(__name__)

BASE_URL = "https://pokeapi.co/api/v2"

class Pokemon:
    def __init__(self):
        self.id = 0
        self.nome = ""
        self.altura = 0.0
        self.peso = 0.0
        self.tipos = []
        self.habilidades = []
        self.movimentos = []
        self.habitat = "Não informado"
        self.descricao = "Não informada"
        self.taxa_captura = "Não informada"
        self.evolucoes = []
        self.localizacoes = []
        self.imagem = ""


def fazer_requisicao(url):
    try:
        resposta = requests.get(url, timeout=10)

        if resposta.status_code == 200:
            return resposta.json()
        elif resposta.status_code == 404:
            return None
        else:
            return None

    except requests.exceptions.RequestException:
        return None


def formatar_nome(texto):
    return texto.replace("-", " ").title()


def buscar_dados(nome_ou_id):
    url = f"{BASE_URL}/pokemon/{nome_ou_id}"
    dados = fazer_requisicao(url)

    if not dados:
        return None

    pokemon = Pokemon()
    pokemon.id = dados.get("id", 0)
    pokemon.nome = formatar_nome(dados.get("name", ""))
    pokemon.altura = dados.get("height", 0) / 10
    pokemon.peso = dados.get("weight", 0) / 10
    pokemon.imagem = dados.get("sprites", {}).get("front_default", "")

    for tipo in dados.get("types", []):
        pokemon.tipos.append(formatar_nome(tipo["type"]["name"]))

    for habilidade in dados.get("abilities", []):
        pokemon.habilidades.append(formatar_nome(habilidade["ability"]["name"]))

    for movimento in dados.get("moves", [])[:10]:
        pokemon.movimentos.append(formatar_nome(movimento["move"]["name"]))

    return pokemon


def buscar_dados_species(pokemon, nome_ou_id):
    url = f"{BASE_URL}/pokemon-species/{nome_ou_id}"
    dados = fazer_requisicao(url)

    if not dados:
        return pokemon

    habitat = dados.get("habitat")
    if habitat and habitat.get("name"):
        pokemon.habitat = formatar_nome(habitat["name"])

    taxa = dados.get("capture_rate")
    if taxa is not None:
        pokemon.taxa_captura = taxa

    entradas_textos = dados.get("flavor_text_entries", [])

    descricao_pt = None
    descricao_en = None

    for entrada in entradas_textos:
        idioma = entrada["language"]["name"]
        texto = entrada["flavor_text"].replace("\n", " ").replace("\f", " ")

        if idioma == "pt":
            descricao_pt = texto
            break
        elif idioma == "en" and descricao_en is None:
            descricao_en = texto

    if descricao_pt:
        pokemon.descricao = descricao_pt
    elif descricao_en:
        pokemon.descricao = descricao_en

    evolucao_chain = dados.get("evolution_chain")
    if evolucao_chain and evolucao_chain.get("url"):
        pokemon.evolucoes = buscar_evolucoes(evolucao_chain["url"])

    return pokemon


def extrair_evolucoes_da_chain(chain, lista):
    if not chain:
        return

    especie = chain.get("species", {})
    nome = especie.get("name")
    if nome:
        lista.append(formatar_nome(nome))

    for evolucao in chain.get("evolves_to", []):
        extrair_evolucoes_da_chain(evolucao, lista)


def buscar_evolucoes(url):
    dados = fazer_requisicao(url)

    if not dados:
        return []

    lista_evolucoes = []
    chain = dados.get("chain")

    extrair_evolucoes_da_chain(chain, lista_evolucoes)

    evolucoes_sem_duplicados = []
    for evo in lista_evolucoes:
        if evo not in evolucoes_sem_duplicados:
            evolucoes_sem_duplicados.append(evo)

    return evolucoes_sem_duplicados


def buscar_localizacoes(nome_ou_id):
    url = f"{BASE_URL}/pokemon/{nome_ou_id}/encounters"
    dados = fazer_requisicao(url)

    if dados is None:
        return []

    localizacoes = []

    for local in dados:
        area = local.get("location_area", {})
        nome_area = area.get("name")
        if nome_area:
            localizacoes.append(formatar_nome(nome_area))

    return localizacoes


def buscar_pokemon_completo(nome_ou_id):
    pokemon = buscar_dados(nome_ou_id)

    if not pokemon:
        return None

    pokemon = buscar_dados_species(pokemon, nome_ou_id)
    pokemon.localizacoes = buscar_localizacoes(nome_ou_id)

    return pokemon

def buscar_todos_os_pokemons():
    url = f"{BASE_URL}/pokemon?limit=2000&offset=0"
    dados = fazer_requisicao(url)

    if not dados:
        return []

    lista = []

    for item in dados.get("results", []):
        nome = formatar_nome(item["name"])

        partes = item["url"].strip("/").split("/")
        pokemon_id = partes[-1]

        lista.append({
            "id": pokemon_id,
            "nome": nome
        })

    return lista

@app.route("/", methods=["GET", "POST"])
def index():
    pokemon = None
    erro = None

    if request.method == "POST":
        nome_ou_id = request.form.get("pokemon", "").strip().lower()

        if not nome_ou_id:
            erro = "Digite o nome ou número do Pokémon."
        else:
            pokemon = buscar_pokemon_completo(nome_ou_id)
            if not pokemon:
                erro = "Pokémon não encontrado."

    return render_template("index.html", pokemon=pokemon, erro=erro)


if __name__ == "__main__":
    app.run(debug=True)