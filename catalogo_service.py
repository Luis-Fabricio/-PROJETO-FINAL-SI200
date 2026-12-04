%%writefile catalogo_service.py
import math
from titulo import Titulo, Filme, Serie

class CatalogoService:
    """
    Classe responsável por consultas e processamento estatístico 
    do catálogo de filmes e séries 
    """

    def __init__(self, titulos: list):
        self.titulos = titulos

    def _extrair_generos(self, obra) -> list:
        """Separa e limpa múltiplos gêneros cadastrados (ex: 'Action, Drama')."""
        if not obra.genero:
            return []
        return [g.strip() for g in str(obra.genero).split(',') if g.strip()]

    
    # 1-  CONSULTAS
    

    def top_n(self, n: int = 10, criterio: str = 'nota') -> list:
       
        crit = criterio.lower()
        if crit in ['popularidade', 'bilheteria']:
            key_func = lambda t: getattr(t, 'bilheteria', getattr(t, 'popularidade', 0.0))
        elif crit in ['nota_critica', 'critica']:
            key_func = lambda t: getattr(t, 'nota_critica', 0)
        else:
            key_func = lambda t: getattr(t, 'nota', 0.0)

        return sorted(self.titulos, key=key_func, reverse=True)[:n]

    def filtrar_por_genero_e_anos(self, genero: str, ano_inicio: int, ano_fim: int) -> list:
        
        genero_busca = genero.strip().lower()
        resultado = []

        for obra in self.titulos:
            if ano_inicio <= obra.ano <= ano_fim:
                generos_obra = [g.lower() for g in self._extrair_generos(obra)]
                if any(genero_busca in g for g in generos_obra):
                    resultado.append(obra)

        return resultado

    def buscar_por_palavra_chave(self, termo: str) -> list:
        
        termo_lower = termo.strip().lower()
        return [obra for obra in self.titulos if termo_lower in obra.titulo.lower()]

    
    # 2  ESTATÍSTICAS
    

    def media_nota_por_genero(self) -> dict:
        
        soma_notas = {}
        qtd_obras = {}

        for obra in self.titulos:
            for g in self._extrair_generos(obra):
                soma_notas[g] = soma_notas.get(g, 0.0) + float(obra.nota)
                qtd_obras[g] = qtd_obras.get(g, 0) + 1

        return {g: round(soma_notas[g] / qtd_obras[g], 2) for g in soma_notas}

    def duracao_media_por_decada(self) -> dict:
        
        soma_duracao = {}
        qtd_filmes = {}

        for obra in self.titulos:
            dur = getattr(obra, 'duracao', 0)
            if isinstance(obra, Filme) and dur > 0 and obra.ano:
                decada = (int(obra.ano) // 10) * 10
                soma_duracao[decada] = soma_duracao.get(decada, 0.0) + float(dur)
                qtd_filmes[decada] = qtd_filmes.get(decada, 0) + 1

        decadas_ordenadas = sorted(soma_duracao.keys())
        return {d: round(soma_duracao[d] / qtd_filmes[d], 1) for d in decadas_ordenadas}

    def ranking_generos(self, por: str = 'quantidade') -> dict:
       
        if por.lower() == 'nota':
            medias = self.media_nota_por_genero()
            return dict(sorted(medias.items(), key=lambda item: item[1], reverse=True))
        else:
            qtd = {}
            for obra in self.titulos:
                for g in self._extrair_generos(obra):
                    qtd[g] = qtd.get(g, 0) + 1
            return dict(sorted(qtd.items(), key=lambda item: item[1], reverse=True))

    def correlacao_popularidade_nota(self, apenas_com_bilheteria: bool = True) -> float:
        
        if apenas_com_bilheteria:
            obras_validas = [o for o in self.titulos if float(getattr(o, 'bilheteria', 0.0)) > 0]
        else:
            obras_validas = self.titulos

        pops = [float(o.bilheteria) for o in obras_validas]
        notas = [float(o.nota) for o in obras_validas]

        n = len(pops)
        if n < 2:
            return 0.0

        media_pop = sum(pops) / n
        media_nota = sum(notas) / n

        num = sum((pops[i] - media_pop) * (notas[i] - media_nota) for i in range(n))
        den_pop = sum((pops[i] - media_pop) ** 2 for i in range(n))
        den_nota = sum((notas[i] - media_nota) ** 2 for i in range(n))

        den = math.sqrt(den_pop * den_nota)
        if den == 0:
            return 0.0

        return round(num / den, 4)
