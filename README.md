# Prompt Organizer

Ferramenta de linha de comando, leve e **100% offline**, que transforma um pedido escrito informalmente em um prompt organizado e estruturado em Markdown, pronto para ser copiado e enviado a qualquer IA.

> **A versão 0.1 não usa inteligência artificial nem APIs.** Ela escolhe o template com regras e palavras-chave. Ela não responde ao seu pedido: apenas o reorganiza.

## Problema que resolve

Muita gente sabe o que quer pedir a uma IA, mas não sabe estruturar o pedido. O Prompt Organizer pega o texto como você o escreveu, preserva-o integralmente e o encaixa em um modelo com objetivo, contexto, diretrizes e formato de saída esperado.

## Funcionalidades da v0.1

- Lê um arquivo `.txt` (UTF-8) com o pedido.
- Classifica o tipo provável da tarefa por palavras-chave: `study`, `creation`, `analysis`, `summary`, `review` ou `general`.
- Gera um prompt em Markdown com seções fixas por template.
- Preserva o texto original, sem alterações de conteúdo.
- Permite escolher o tipo manualmente (`--type`) e o caminho de saída (`-o`).
- Pede confirmação antes de sobrescrever um arquivo existente.
- Usa apenas a biblioteca padrão do Python.

## Requisitos

- Python 3.10 ou superior.
- Nenhuma dependência externa.

```bash
git clone https://github.com/luizoads/Prompt-Organizer
cd prompt-organizer
```

## Como executar

```bash
python main.py pedido.txt
```

Isso gera `pedido.md` ao lado do arquivo original.

### Exemplos de uso

```bash
# Saída automática (pedido.txt -> pedido.md)
python main.py pedido.txt

# Caminho de saída personalizado (deve terminar em .md)
python main.py pedido.txt -o meu_prompt.md

# Escolher o template manualmente (prevalece sobre a classificação)
python main.py pedido.txt --type summary

# Sobrescrever sem perguntar (útil em scripts)
python main.py pedido.txt -y
```

Tipos disponíveis: `study`, `creation`, `analysis`, `summary`, `review`, `general`.

### Códigos de saída

| Código | Significado |
|-------:|-------------|
| 0 | Sucesso |
| 1 | Erro no arquivo de entrada (inexistente, extensão inválida, vazio, não UTF-8) |
| 2 | Uso incorreto dos argumentos |
| 3 | Erro no arquivo de saída (extensão, pasta inexistente, falha ao gravar) |
| 4 | Operação cancelada na confirmação de sobrescrita |

## Exemplo de entrada e saída

Entrada (`examples/pedido.txt`):

```text
Quero aprender o conceito de recursão em Python.
Sou iniciante e já sei o básico de funções e laços.
Me explique com exemplos simples, sem usar termos muito técnicos.
```

Comando:

```bash
python main.py examples/pedido.txt
```

Saída (`examples/pedido.md`):

````markdown
# Prompt: Estudo e aprendizagem

## Objetivo

Ajudar a compreender o assunto descrito no pedido abaixo, com explicações didáticas e foco no entendimento.

## Contexto e pedido original

Pedido do usuário, preservado sem alterações:

```text
Quero aprender o conceito de recursão em Python.
Sou iniciante e já sei o básico de funções e laços.
Me explique com exemplos simples, sem usar termos muito técnicos.
```

## Diretrizes

- Explique os conceitos de maneira clara.
- Priorize a compreensão, não apenas a resposta final.
- Utilize exemplos quando forem úteis.
- Respeite o nível de conhecimento indicado pelo usuário.

## Formato de saída esperado

- Explicação organizada, do mais simples ao mais detalhado.
- Exemplos quando ajudarem a compreender.
- Se o pedido envolver exercícios, mostre o raciocínio passo a passo.
````

## Como funciona a classificação

O classificador (`src/prompt_organizer/classifier.py`) é simples e previsível:

1. O texto e as palavras-chave são normalizados: minúsculas e sem acentos.
2. Cada palavra-chave é procurada como **palavra ou expressão completa** (`aula` não casa com `saulado`).
3. Cada palavra-chave encontrada soma seu peso à categoria, uma única vez: **1** para palavras genéricas (`criar`, `avaliar`), **2** para específicas (`resumir`, `conceito`) e **3** para expressões (`me explique`, `principais pontos`).
4. Vence a categoria com maior pontuação.
5. Em caso de **empate** ou **nenhuma evidência**, usa-se o template `general`.

Assim, uma palavra genérica não supera sinais mais específicos: em "Crie um resumo do capítulo", `crie` vale 1 e `resumo` vale 2, então o tipo é `summary`.

Para ajustar o comportamento, edite apenas o dicionário `KEYWORDS` em `classifier.py`. O classificador não conhece templates nem Markdown, então pode ser trocado por outro sistema no futuro.

## Limitações conhecidas

- A classificação usa palavras-chave, não compreensão do significado. Frases ambíguas ou sem palavras reconhecidas caem no template `general`.
- Só as formas de palavras listadas em `KEYWORDS` são reconhecidas (por exemplo, `resuma` e `resumir`, mas não `resumindo`).
- Pedidos que misturam várias tarefas com o mesmo peso resultam em `general`; use `--type` para decidir.
- Aceita apenas arquivos `.txt` em UTF-8; as quebras de linha são normalizadas para `\n`.
- O texto dos templates está em português.

## Testes

```bash
python -m unittest discover -s tests -v
```

Os testes não dependem de internet nem de serviços externos.

## Estrutura do projeto

```text
prompt-organizer/
├── main.py                      # ponto de entrada (python main.py ...)
├── src/prompt_organizer/
│   ├── main.py                  # CLI e coordenação do fluxo
│   ├── parser.py                # leitura e validação do arquivo de entrada
│   ├── classifier.py            # classificação por palavras-chave
│   ├── templates.py             # templates por categoria
│   └── formatter.py             # montagem do Markdown final
├── tests/
├── examples/pedido.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Roadmap

Nada abaixo está implementado na v0.1.

- **v0.1.1**: modo interativo e melhorias de usabilidade.
- **v0.2**: novos templates e configuração personalizada de palavras-chave.
- **v0.5**: interface gráfica simples.
- **v1.0**: integração opcional com uma API de IA para interpretação semântica e aprimoramento dos prompts.
- **v2.0**: suporte a múltiplos provedores, documentos adicionais e funcionalidades mais avançadas.

## Licença

MIT. Veja o arquivo [LICENSE](LICENSE).
