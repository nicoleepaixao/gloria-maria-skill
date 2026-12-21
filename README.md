# /gloria-maria

Cotações de viagem com roteiro dia a dia, entregues em um PDF.

## O que faz

É um agente de viagens. Ele monta o roteiro, pesquisa os preços no navegador e gera o PDF "Expedição": escuro, vertical e com fotos de página inteira.

Nada é inventado: cada preço vem de uma pesquisa feita na hora, com a data da consulta. O que for estimativa aparece como estimado.

## Quando usar

Quando você quer comparar uma viagem de verdade: quanto custa, o que fazer em cada dia e onde reservar.

## Como funciona

1. Roteiro. Combina datas e destinos, em bases de 2 a 4 noites.
2. Cotação. Pesquisa voos, hotéis, Airbnb, passeios, seguro e exigências de entrada.
3. Fotos. Reúne imagens dos lugares, comidas e hotéis e confere se são do lugar certo.
4. PDF. Os scripts em Python montam abertura, capítulos, mapas e fechamento.
5. Conferência. Procura página vazia, foto errada e soma que não fecha antes de entregar.

## O que sai no PDF

- Capa, itinerário e o que está ou não incluído
- Valor em 3 níveis: econômico, intermediário e conforto
- Mapa, ficha do país e capítulos dia a dia
- Hotéis, Airbnb e como chegar a cada trecho
- Passeios com agência e contato, e o que comer
- Documentos, seguro, câmbio, links confiáveis e checklist

## O que precisa

- Um agente com acesso ao navegador, para cotar
- Python, para gerar o PDF
- As fontes Cormorant Garamond e Manrope

## Com a sua cara

Os scripts ficam com você. Mude cores, fontes e seções neles, e os próximos PDFs seguem o seu padrão.

## Instalação

Peça ao seu agente: "Instale a skill gloria-maria a partir de https://github.com/nicoleepaixao/gloria-maria-skill na minha pasta de skills. Antes, leia os arquivos e me mostre o que ela faz."

## Arquivos

- `SKILL.md`: instruções da skill
- `scripts/`: geração do PDF e mapas

Os scripts usam o caminho fixo `/home/claude/`. Baixe as fontes no Google Fonts para `/home/claude/fonts/`.

## Licença e nome

Licença MIT. O nome é uma homenagem à jornalista Glória Maria; este projeto não tem vínculo com ela nem com a família.
