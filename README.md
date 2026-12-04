# Cine-Analytics

Programa em Python que carrega um catálogo de filmes e séries a partir de um arquivo CSV e permite fazer consultas, estatísticas e análises sobre notas, gêneros, anos, duração e bilheteria, por meio de um menu interativo no terminal.

Trabalho de Programação 2.

## Estrutura do projeto

| Arquivo | Responsabilidade |
|---|---|
| `titulo.py` | Modelo: classes `Titulo` (superclasse), `Filme` e `Serie` |
| `leitor.py` | Leitura e tratamento do CSV (`carregar_catalogo`) |
| `catalogo_service.py` | Consultas, filtros e estatísticas (`CatalogoService`) |
| `main.py` | Menu interativo (entrada, validação e exibição) |
| `test_catalogo.py` | Testes automatizados |
| `filmes.csv` | Base de dados (1004 títulos) |

## Diagrama de classes

```mermaid
classDiagram
    class Titulo {
        +str titulo
        +str diretor
        +int ano
        +str genero
        +float nota
        +int nota_critica
        +float bilheteria
        +__str__() str
    }
    class Filme {
        +int duracao
        +__str__() str
    }
    class Serie {
        +int temporadas
        +__str__() str
    }
    class CatalogoService {
        +list titulos
        +top_n(n, criterio) list
        +filtrar_por_genero_e_anos(genero, ano_inicio, ano_fim) list
        +buscar_por_palavra_chave(termo) list
        +media_nota_por_genero() dict
        +duracao_media_por_decada() dict
        +ranking_generos(por) dict
        +correlacao_popularidade_nota(apenas_com_bilheteria) float
    }
    class Leitor {
        <<módulo leitor.py>>
        +carregar_catalogo(caminho_arquivo) list
    }
    class Main {
        <<módulo main.py>>
        +main()
    }
    Titulo <|-- Filme
    Titulo <|-- Serie
    Leitor ..> Titulo : cria
    CatalogoService o-- Titulo : usa lista de
    Main ..> Leitor : chama
    Main ..> CatalogoService : chama
```

### Fluxo

`filmes.csv` → `leitor.py` (lista de objetos) → `CatalogoService` (consultas e estatísticas) → `main.py` (menu e saída na tela).

Os métodos do `CatalogoService` não usam `print` nem `input`. Toda a interação com o usuário fica no `main.py`.

## Como rodar

Requisitos: Python 3.8 ou superior. Não é necessário instalar nenhuma biblioteca.

1. Deixe todos os arquivos na mesma pasta.
2. No terminal, dentro dessa pasta, execute:

```bash
python main.py
```

(Em alguns sistemas, use `python3 main.py`.)

### Menu

```
1. Exibir Top 10 filmes mais bem avaliados
2. Filtrar por gênero e intervalo de anos
3. Média de duração dos filmes por década
4. Ranking de gêneros mais populares
5. Buscar título por palavra-chave
0. Sair
```

O programa valida as entradas: letras no lugar de números, opções fora do menu e anos fora do intervalo são recusados com uma mensagem. Se o ano inicial for maior que o final, os valores são invertidos.

### Versão em notebook

O arquivo `cine_analytics.ipynb` roda no Google Colab e inclui gráficos para as perguntas de análise.

### Formato do CSV

Colunas: `titulo, diretor, ano, duracao, genero, nota, nota_critica, bilheteria, tipo`.

- `tipo` pode ser `Filme` ou `Serie`. Para séries, a coluna `duracao` guarda o número de temporadas.
- O separador (`,` ou `;`) é detectado automaticamente.
- Nota com vírgula decimal é aceita. Gênero vazio vira "Sem gênero".
- Linhas com dado inválido (por exemplo, ano ou nota não numéricos) são ignoradas, com um aviso na tela.
- Mais de um gênero na mesma célula deve ser separado por vírgula (entre aspas no CSV).

## Testes

```bash
python -m unittest test_catalogo -v
```

São 17 testes, cobrindo:

- **Modelo:** herança, conversão de tipos e `__str__`.
- **Leitor:** carregamento do CSV real e descarte de linhas inválidas (ano inválido, nota vazia, título vazio).
- **Consultas:**
  - o filtro por gênero e anos devolve apenas obras dentro do intervalo (em dados de teste e no CSV real);
  - filtro com vários gêneros e filtro sem resultado;
  - Top N por nota e por bilheteria;
  - busca por palavra-chave sem diferenciar maiúsculas.
- **Estatísticas:** média de nota por gênero, duração média por década (ignorando séries), ordenação do ranking e correlação (caso perfeito e caso com poucos dados).

## Análise dos dados e conclusões

Base: 1004 títulos (994 filmes e 10 séries), de 1920 a 2023.

### Filmes mais longos têm notas maiores?

Há uma relação positiva, mas fraca. A correlação entre duração e nota (filmes) é de **0,27**. Filmes com 150 minutos ou mais (166 filmes) têm nota média de **8,12**, contra **7,92** dos filmes com menos de 100 minutos (179 filmes). Uma possível explicação é que a base reúne títulos bem avaliados, e muitas produções longas são grandes obras reconhecidas. A correlação não prova que a duração causa a nota.

### Qual gênero tem a melhor média?

| Posição | Gênero | Nota média | Títulos |
|---|---|---|---|
| 1 | Sci-Fi | 8,70 | 3 |
| 2 | Western | 8,15 | 2 |
| 3 | Mystery | 8,10 | 9 |
| 4 | Crime | 8,06 | 107 |
| 5 | Action | 7,99 | 188 |

Sci-Fi e Western lideram, mas com poucos títulos, então a média é pouco confiável. Entre os gêneros com muitos títulos, **Crime** tem a melhor média (8,06). As médias dos gêneros grandes ficam muito próximas (entre 7,9 e 8,1), o que mostra que o gênero, sozinho, diferencia pouco a nota.

### Popularidade e nota têm correlação?

Quase nenhuma. A correlação entre bilheteria e nota é de **0,11**. Ter muita bilheteria não garante nota alta, e há títulos muito bem avaliados com bilheteria modesta (por exemplo, *Um Sonho de Liberdade*, com US$ 28 milhões).

### Como a produção por gênero evoluiu?

A quantidade de títulos na base cresce bastante ao longo das décadas: 11 nos anos 1920, 88 nos anos 1980, 221 nos anos 2000 e 241 nos anos 2010 (os anos 2020 têm só 39, por ser uma década incompleta).

Os cinco gêneros mais frequentes se comportaram assim:

- **Drama** domina até os anos 1990 e continua forte (59 títulos nos anos 2010), mas sua participação cai.
- **Action** cresce muito: de 2 títulos nos anos 1920 para 62 nos anos 2010, passando o Drama como gênero mais frequente nessa década.
- **Comedy** foi muito forte nos anos 1930 (10 títulos) e depois se mantém estável, com crescimento lento.
- **Crime** teve pico nos anos 1950 (15 títulos) e nos anos 2000 (26 títulos).
- **Biography** praticamente só aparece a partir dos anos 1960.

### Duração dos filmes ao longo do tempo

A duração média cresce: de **86 minutos** nos anos 1920 para **128,5 minutos** nos anos 2010 e **142,9 minutos** nos anos 2020 (poucos filmes nessa última década).

### Limitações

- Só 10 títulos são séries, então as conclusões valem principalmente para filmes.
- Alguns títulos têm bilheteria zero (dado ausente). A correlação ignora esses casos.
- Cada título tem apenas um gênero cadastrado, o que limita a análise por gênero.
- A base reúne títulos bem avaliados, então as notas variam pouco e os resultados não representam toda a produção audiovisual.

## Divisão do trabalho

- **Membro 1:** modelagem e leitura (`titulo.py`, `leitor.py`)
- **Membro 2:** consultas e estatísticas (`catalogo_service.py`)
- **Membro 3:** interface e menu (`main.py`)
- **Membro 4:** documentação, testes e análise (`README.md`, `test_catalogo.py`, roteiro do vídeo)
