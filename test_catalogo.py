import unittest

from titulo import Titulo, Filme, Serie
from leitor import carregar_catalogo
from catalogo_service import CatalogoService


def criar_catalogo_pequeno():
    return [
        Filme("A", "Dir1", 2010, 100, "Drama", 8.0, 80, 10.0),
        Filme("B", "Dir2", 2015, 150, "Action, Drama", 9.0, 90, 200.0),
        Filme("C", "Dir3", 2020, 200, "Drama", 7.0, 70, 50.0),
        Filme("D", "Dir4", 1995, 120, "Action", 6.0, 60, 0.0),
        Serie("E Batman", "Dir5", 2012, 3, "Crime", 9.5, 95, 0.0),
    ]


class TestModelo(unittest.TestCase):
    def test_heranca(self):
        self.assertTrue(issubclass(Filme, Titulo))
        self.assertTrue(issubclass(Serie, Titulo))

    def test_conversao_de_tipos(self):
        f = Filme("X", "D", "2001", "90", "Drama", "7.5", "70", "1.5")
        self.assertEqual(f.ano, 2001)
        self.assertEqual(f.duracao, 90)
        self.assertEqual(f.nota, 7.5)

    def test_str_contem_tipo(self):
        self.assertIn("[Filme]", str(criar_catalogo_pequeno()[0]))
        self.assertIn("[Série]", str(criar_catalogo_pequeno()[4]))


class TestLeitor(unittest.TestCase):
    def test_carrega_csv_real(self):
        catalogo = carregar_catalogo("filmes.csv")
        self.assertGreater(len(catalogo), 900)
        self.assertTrue(all(isinstance(t, Titulo) for t in catalogo))
        self.assertTrue(any(isinstance(t, Serie) for t in catalogo))

    def test_dados_invalidos_sao_ignorados(self):
        import os, tempfile
        conteudo = (
            "titulo,diretor,ano,duracao,genero,nota,nota_critica,bilheteria,tipo\n"
            "Bom,Fulano,2000,100,Drama,\"8,5\",80,10,Filme\n"
            "AnoRuim,Fulano,abc,100,Drama,8.0,80,10,Filme\n"
            "NotaVazia,Fulano,2000,100,Drama,,80,10,Filme\n"
            ",Fulano,2000,100,Drama,8.0,80,10,Filme\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(conteudo)
            caminho = f.name
        try:
            catalogo = carregar_catalogo(caminho)
        finally:
            os.remove(caminho)
        self.assertEqual([t.titulo for t in catalogo], ["Bom"])
        self.assertEqual(catalogo[0].nota, 8.5)


class TestConsultas(unittest.TestCase):
    def setUp(self):
        self.servico = CatalogoService(criar_catalogo_pequeno())

    def test_filtro_retorna_so_dentro_do_intervalo(self):
        res = self.servico.filtrar_por_genero_e_anos("Drama", 2010, 2015)
        self.assertEqual(sorted(o.titulo for o in res), ["A", "B"])
        self.assertTrue(all(2010 <= o.ano <= 2015 for o in res))

    def test_filtro_com_multiplos_generos(self):
        res = self.servico.filtrar_por_genero_e_anos("action", 1990, 2020)
        self.assertEqual(sorted(o.titulo for o in res), ["B", "D"])

    def test_filtro_sem_resultado(self):
        self.assertEqual(self.servico.filtrar_por_genero_e_anos("Terror", 1900, 2100), [])

    def test_filtro_no_csv_real(self):
        servico = CatalogoService(carregar_catalogo("filmes.csv"))
        res = servico.filtrar_por_genero_e_anos("Action", 2010, 2020)
        self.assertGreater(len(res), 0)
        self.assertTrue(all(2010 <= o.ano <= 2020 for o in res))

    def test_top_n_por_nota(self):
        top = self.servico.top_n(2, "nota")
        self.assertEqual([o.titulo for o in top], ["E Batman", "B"])

    def test_top_n_por_bilheteria(self):
        self.assertEqual(self.servico.top_n(1, "bilheteria")[0].titulo, "B")

    def test_busca_por_palavra_chave_ignora_maiusculas(self):
        res = self.servico.buscar_por_palavra_chave("BATMAN")
        self.assertEqual([o.titulo for o in res], ["E Batman"])


class TestEstatisticas(unittest.TestCase):
    def setUp(self):
        self.servico = CatalogoService(criar_catalogo_pequeno())

    def test_media_nota_por_genero(self):
        medias = self.servico.media_nota_por_genero()
        self.assertEqual(medias["Drama"], 8.0)   # (8 + 9 + 7) / 3
        self.assertEqual(medias["Action"], 7.5)  # (9 + 6) / 2
        self.assertEqual(medias["Crime"], 9.5)

    def test_duracao_media_por_decada_ignora_series(self):
        dados = self.servico.duracao_media_por_decada()
        self.assertEqual(dados[2010], 125.0)  # (100 + 150) / 2
        self.assertEqual(dados[2020], 200.0)
        self.assertEqual(dados[1990], 120.0)

    def test_ranking_generos_ordenado(self):
        valores = list(self.servico.ranking_generos("quantidade").values())
        self.assertEqual(valores, sorted(valores, reverse=True))
        self.assertEqual(list(self.servico.ranking_generos("nota"))[0], "Crime")

    def test_correlacao_perfeita(self):
        obras = [
            Filme("1", "d", 2000, 100, "Drama", 5.0, 50, 10.0),
            Filme("2", "d", 2001, 100, "Drama", 6.0, 50, 20.0),
            Filme("3", "d", 2002, 100, "Drama", 7.0, 50, 30.0),
        ]
        self.assertEqual(CatalogoService(obras).correlacao_popularidade_nota(), 1.0)

    def test_correlacao_com_poucos_dados(self):
        self.assertEqual(CatalogoService([]).correlacao_popularidade_nota(), 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
