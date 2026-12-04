%%writefile main.py
from leitor import carregar_catalogo
from catalogo_service import CatalogoService

ANO_MIN = 1880
ANO_MAX = 2100


def ler_inteiro(mensagem: str, minimo: int, maximo: int) -> int:
    """Pede um inteiro ao usuário até receber um valor válido no intervalo."""
    while True:
        entrada = input(mensagem).strip()
        try:
            valor = int(entrada)
        except ValueError:
            print("Entrada inválida: digite apenas números inteiros.")
            continue
        if not minimo <= valor <= maximo:
            print(f"Valor fora do intervalo permitido ({minimo} a {maximo}).")
            continue
        return valor


def ler_texto(mensagem: str) -> str:
    """Pede um texto não vazio ao usuário."""
    while True:
        entrada = input(mensagem).strip()
        if entrada:
            return entrada
        print("Entrada vazia: digite algum texto.")


def exibir_lista(obras: list, limite: int = 50):
    if not obras:
        print("Nenhum resultado encontrado.")
        return
    for i, obra in enumerate(obras[:limite], start=1):
        print(f"{i:>3}. {obra}")
    if len(obras) > limite:
        print(f"... e mais {len(obras) - limite} resultado(s). Total: {len(obras)}.")
    else:
        print(f"Total: {len(obras)} resultado(s).")


def opcao_top10(servico: CatalogoService):
    print("\n--- Top 10 filmes mais bem avaliados ---")
    exibir_lista(servico.top_n(10, "nota"))


def opcao_filtro(servico: CatalogoService):
    print("\n--- Filtrar por gênero e intervalo de anos ---")
    genero = ler_texto("Gênero (ex.: Drama, Action, Crime): ")
    ano_ini = ler_inteiro("Ano inicial: ", ANO_MIN, ANO_MAX)
    ano_fim = ler_inteiro("Ano final: ", ANO_MIN, ANO_MAX)
    if ano_ini > ano_fim:
        print("Ano inicial maior que o final; os valores foram invertidos.")
        ano_ini, ano_fim = ano_fim, ano_ini
    print()
    exibir_lista(servico.filtrar_por_genero_e_anos(genero, ano_ini, ano_fim))


def opcao_duracao_decada(servico: CatalogoService):
    print("\n--- Duração média dos filmes por década ---")
    dados = servico.duracao_media_por_decada()
    if not dados:
        print("Sem dados de duração disponíveis.")
        return
    for decada, media in dados.items():
        print(f"{decada}s: {media} min")


def opcao_ranking_generos(servico: CatalogoService):
    print("\n--- Ranking de gêneros mais populares ---")
    ranking = servico.ranking_generos("quantidade")
    if not ranking:
        print("Sem dados de gênero disponíveis.")
        return
    medias = servico.media_nota_por_genero()
    for i, (genero, qtd) in enumerate(ranking.items(), start=1):
        print(f"{i:>2}. {genero:<15} {qtd:>4} título(s) | nota média: {medias.get(genero, 0)}")
    corr = servico.correlacao_popularidade_nota()
    print(f"\nCorrelação entre bilheteria e nota: {corr}")


def opcao_busca(servico: CatalogoService):
    print("\n--- Buscar título por palavra-chave ---")
    termo = ler_texto("Palavra-chave: ")
    print()
    exibir_lista(servico.buscar_por_palavra_chave(termo))


def exibir_menu():
    print("\n================ BEM-VINDO AO CINE-ANALYTICS ================")
    print("1. Exibir Top 10 filmes mais bem avaliados")
    print("2. Filtrar por gênero e intervalo de anos")
    print("3. Média de duração dos filmes por década")
    print("4. Ranking de gêneros mais populares")
    print("5. Buscar título por palavra-chave")
    print("0. Sair")
    print("=============================================================")


def main():
    try:
        catalogo = carregar_catalogo("filmes.csv")
    except FileNotFoundError:
        print("Erro: arquivo 'filmes.csv' não encontrado na pasta do programa.")
        return

    if not catalogo:
        print("Erro: nenhum título válido foi carregado do CSV.")
        return

    print(f"{len(catalogo)} títulos carregados com sucesso.")
    servico = CatalogoService(catalogo)

    acoes = {
        1: opcao_top10,
        2: opcao_filtro,
        3: opcao_duracao_decada,
        4: opcao_ranking_generos,
        5: opcao_busca,
    }

    while True:
        exibir_menu()
        opcao = ler_inteiro("Escolha uma opção: ", 0, 5)
        if opcao == 0:
            print("Encerrando o programa. Até logo!")
            break
        acoes[opcao](servico)


if __name__ == "__main__":
    main()
