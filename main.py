import requests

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


def fazer_requisicao(url):
    """Faz uma requisição GET e devolve JSON ou None se der erro."""
    try:
        resposta = requests.get(url, timeout=10)

        if resposta.status_code == 200:
            return resposta.json()
        elif resposta.status_code == 404:
            return None
        else:
            print(f"Erro na API. Código HTTP: {resposta.status_code}")
            return None

    except requests.exceptions.ConnectionError:
        print("Erro: não foi possível conectar à API. Verifique sua internet.")
        return None
    except requests.exceptions.Timeout:
        print("Erro: a requisição demorou demais.")
        return None
    except requests.exceptions.RequestException as erro:
        print(f"Erro inesperado: {erro}")
        return None


def formatar_nome(texto):
    return texto.replace("-", " ").title()


def buscar_dados(nome_ou_id):
    """Busca dados do endpoint /pokemon/{nome_ou_id}"""
    url = f"{BASE_URL}/pokemon/{nome_ou_id}"
    dados = fazer_requisicao(url)

    if not dados:
        return None

    pokemon = Pokemon()
    pokemon.id = dados.get("id", 0)
    pokemon.nome = formatar_nome(dados.get("name", ""))

    pokemon.altura = dados.get("height", 0) / 10
    pokemon.peso = dados.get("weight", 0) / 10

    tipos = dados.get("types", [])
    for tipo in tipos:
        nome_tipo = tipo["type"]["name"]
        pokemon.tipos.append(formatar_nome(nome_tipo))

    habilidades = dados.get("abilities", [])
    for habilidade in habilidades:
        nome_habilidade = habilidade["ability"]["name"]
        pokemon.habilidades.append(formatar_nome(nome_habilidade))

    movimentos = dados.get("moves", [])
    for movimento in movimentos[:10]:
        nome_movimento = movimento["move"]["name"]
        pokemon.movimentos.append(formatar_nome(nome_movimento))

    return pokemon


def buscar_dados_species(pokemon, nome_ou_id):
    """Busca dados do endpoint /pokemon-species/{nome_ou_id}"""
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
    """Percorre a árvore de evolução"""
    if not chain:
        return

    especie = chain.get("species", {})
    nome = especie.get("name")
    if nome:
        lista.append(formatar_nome(nome))

    evolui_para = chain.get("evolves_to", [])
    for evolucao in evolui_para:
        extrair_evolucoes_da_chain(evolucao, lista)


def buscar_evolucoes(url):
    """Busca a cadeia evolutiva"""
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
    """Busca os locais onde o Pokémon aparece"""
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
    """Busca todos os dados do Pokémon"""
    pokemon = buscar_dados(nome_ou_id)

    if not pokemon:
        return None

    pokemon = buscar_dados_species(pokemon, nome_ou_id)
    pokemon.localizacoes = buscar_localizacoes(nome_ou_id)

    return pokemon


def exibir_pokemon(pokemon):
    """Mostra os dados na tela"""
    print("\n" + "=" * 50)
    print("POKÉMON ENCONTRADO")
    print("=" * 50)

    print(f"Nome: {pokemon.nome}")
    print(f"Número: {pokemon.id}")
    print(f"Tipo(s): {', '.join(pokemon.tipos) if pokemon.tipos else 'Não informado'}")
    print(f"Altura: {pokemon.altura} m")
    print(f"Peso: {pokemon.peso} kg")

    print("\nHabilidades:")
    if pokemon.habilidades:
        for habilidade in pokemon.habilidades:
            print(f"- {habilidade}")
    else:
        print("- Não informado")

    print("\nMovimentos:")
    if pokemon.movimentos:
        for movimento in pokemon.movimentos:
            print(f"- {movimento}")
    else:
        print("- Não informado")

    print("\nDescrição e Comportamento:")
    print(f"Habitat: {pokemon.habitat}")
    print(f"Descrição: {pokemon.descricao}")

    print("\nAspectos Técnicos:")
    print(f"Taxa de captura: {pokemon.taxa_captura}")

    print("Linha evolutiva:")
    if pokemon.evolucoes:
        print(" -> ".join(pokemon.evolucoes))
    else:
        print("Não informado")

    print("\nLocalizações:")
    if pokemon.localizacoes:
        for local in pokemon.localizacoes[:10]:
            print(f"- {local}")
    else:
        print("- Não disponível")

    print("=" * 50 + "\n")


def listar_pokedex_nacional():
    """Lista os 20 primeiros Pokémon"""
    print("\n" + "=" * 50)
    print("POKÉDEX NACIONAL")
    print("=" * 50)

    for numero in range(1, 21):
        pokemon = buscar_dados(numero)
        if pokemon:
            print(f"{pokemon.id:03d} - {pokemon.nome}")

    print("=" * 50 + "\n")


def listar_pokedex_regional():
    """Lista os 20 primeiros da região Kanto"""
    print("\n" + "=" * 50)
    print("POKÉDEX REGIONAL - KANTO")
    print("=" * 50)

    for numero in range(1, 21):
        pokemon = buscar_dados(numero)
        if pokemon:
            print(f"{pokemon.id:03d} - {pokemon.nome}")

    print("\nRegião Kanto vai do Pokémon 1 ao 151.")
    print("=" * 50 + "\n")


def mostrar_menu():
    print("=" * 50)
    print("         MINHA POKÉDEX EM PYTHON")
    print("=" * 50)
    print("1 - Buscar Pokémon por nome")
    print("2 - Buscar Pokémon por número")
    print("3 - Ver Pokédex Nacional")
    print("4 - Ver Pokédex Regional (Kanto)")
    print("5 - Sair")
    print("=" * 50)


def main():
    while True:
        mostrar_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            nome = input("Digite o nome do Pokémon: ").strip().lower()

            if not nome:
                print("Erro: você precisa digitar um nome.\n")
                continue

            pokemon = buscar_pokemon_completo(nome)

            if pokemon:
                exibir_pokemon(pokemon)
            else:
                print("Pokémon não encontrado.\n")

        elif opcao == "2":
            numero = input("Digite o número do Pokémon: ").strip()

            if not numero.isdigit():
                print("Erro: digite apenas números.\n")
                continue

            pokemon = buscar_pokemon_completo(numero)

            if pokemon:
                exibir_pokemon(pokemon)
            else:
                print("Pokémon não encontrado!\n")

        elif opcao == "3":
            listar_pokedex_nacional()

        elif opcao == "4":
            listar_pokedex_regional()

        elif opcao == "5":
            print("Encerrando a Pokédex. Até logo!")
            break

        else:
            print("Opção inválida. Tente novamente!\n")


if __name__ == "__main__":
    main()