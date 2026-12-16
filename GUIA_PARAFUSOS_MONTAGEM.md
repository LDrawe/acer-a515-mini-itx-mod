# GUIA DE PARAFUSOS E MONTAGEM — EMP Mk1 (`gabinete3D`)

> **Última atualização:** 2026-12-15  
> **Material do gabinete:** PETG Preto Fosco (`6,0 mm` nas paredes principais)  
> **Status:** 100% dentro do estoque real de parafusos do notebook (sobram 10 parafusos reservas).

---

## 1. Balanço do Estoque de Parafusos

| Tipo de Parafuso | Estoque Real | Usados no Projeto | Sobram (Reserva) |
| :--- | :---: | :---: | :---: |
| **`M2 × 4 mm`** *(prateados c/ trava-rosca azul)* | **2** | **2** | **0** *(cravado)* |
| **`M2 × 3 mm`** *(pretos bem curtos)* | **4** | **0** | **4** |
| **`M2.5 × 5 mm`** *(pretos médios c/ trava-rosca azul)* | **5** | **3** | **2** |
| **`M2.5 × 7 mm`** *(pretos longos c/ trava-rosca azul)* | **16** | **12** | **4** |
| **Total** | **27** | **17** | **10** |

---

## 2. Mapa Exato: Qual Parafuso Vai Onde

### A. Placa-Mãe (`Acer LA-E892P`) — 5 parafusos *(standoffs fundidos direto em `05A`, `05B` e `05D` — sem pecinhas soltas!)*
| Pontos | Parafuso | Quantidade | Painel (Monolítico) | Detalhes Técnicos |
| :--- | :--- | :---: | :--- | :--- |
| **`P1` e `P2`** *(furos superiores `Ø 3,0 mm`)* | **`M2 × 4 mm`** *(prateados)* | **2** | **`05D`** *(fundidos)* | Standoff plano `Ø 5,5 × 4,5 mm` (raiz `Ø 6,8 mm`), furo rosca `Ø 2,0 mm` (`5,5 mm` prof.). Passa `1,5 mm` do PCB e entra `2,5 mm` na rosca. |
| **`P5` e `P6`** *(furos inferiores `Ø 4,0 mm`)* | **`M2.5 × 5 mm`** *(pretos médios)* | **2** | **`05B`** (`P5`) e **`05A`** (`P6`) | Standoff `Ø 5,5 × 4,5 mm` + colarinho `Ø 3,50 × 1,0 mm`, furo rosca `Ø 2,2 mm` (`6,5 mm` prof.). Passa `1,5 mm` do PCB e entra `3,5 mm` na rosca. |
| **`P7`** *(5º furo `Ø 3,0 mm` acima do HDMI, reforço I/O)* | **`M2.5 × 5 mm`** *(pretos médios)* | **1** | **`05B`** *(fundido)* | Standoff plano `Ø 5,5 × 4,5 mm` (raiz `Ø 6,8 mm`), furo rosca `Ø 2,2 mm` (`5,5 mm` prof.). Fica em `Z = 117,2 mm` (`4,8 mm` abaixo da junta `122 mm`) e absorve 100% do esforço ao plugar cabos HDMI/USB/RJ45! |

### B. Suportes Internos e Externos — 12 parafusos (`M2.5 × 7 mm`)
| Peça | Parafuso | Quantidade | Onde Entra | Detalhes Técnicos |
| :--- | :--- | :---: | :--- | :--- |
| **Abraçadeiras da Fonte (`07A` e `07B`)** | **`M2.5 × 7 mm`** | **4** *(2 cada)* | Por fora da lateral direita **`06B`** | Cabeça embutida (`Ø 5,6 × 3,5 mm`), passa `2,5 mm` de parede (`Ø 2,9 mm`) e dá **`4,5 mm` de rosca** (`Ø 2,2 mm`) nas orelhas de `07A`/`07B`. |
| **Trava em "L" USB/P2 (`16`)** | **`M2.5 × 7 mm`** | **2** | 1× por cima de **`10`** + 1× por fora de **`06C`** | Cabeça embutida (`3,5 mm`), passa `2,5 mm` e dá **`4,5 mm` de rosca** nos dois pilares da peça `16`. |
| **Suporte Step-Down DC (`18`)** | **`M2.5 × 7 mm`** | **2** | Por fora da frente superior **`03B`** *(laterais do visor)* | Cabeça embutida (`3,5 mm`), passa `2,5 mm` e dá **`4,5 mm` de rosca** nas 2 orelhas de `18`. |
| **Suportes Superiores Xbox 360 (`20A` e `20B`)** | **`M2.5 × 7 mm`** | **4** *(2 cada)* | Por cima através da base de **`20A`/`20B`** em **`02A`/`02B`** | Passa os `4,0 mm` da base (`Ø 2,9 mm`) e entra **`3,0 mm`** em rosca cega de `4,0 mm` (`Ø 2,2 mm`) na ilha sólida do topo (zero invasão nas fans!). |

---

## 3. Peças 100% Encaixe (Sem Parafuso)

- **16 painéis estruturais (`01A`–`06D`):** alinhamento por espigas (`8,0 × 3,6 mm`, folga `0,08 mm`) + travamento por **16 travas borboleta (`17A`–`17P`)** em cavidades cegas internas (`3,2 mm`).
- **4 pés modulares (`08A`–`08D`):** encaixe por 2 espigas cada em `01A`/`01B`.
- **4 molduras/garras de ventoinha (`120 mm`):** agora **fundidas monoliticamente** direto em `01A`, `01B`, `02A` e `02B` (peça contínua sem pinos, cola ou parafusos extras, com **4 travas elásticas *snap-fit*** cada, segura `> 4 kg` mesmo de ponta-cabeça, e com recorte de `12 mm` sobre `X = ±50 mm` para encaixe livre das travas borboleta).
- **Espelho traseiro (`11`) e módulo superior I/O (`10`):** trilhos deslizantes (*slide-in*, folga `0,20 mm`).
- **Prendedores de cabo (`14A/14B`), suporte DC Jack (`15`) e badges 4 cores (`19A–D` e `21A–D`):** encaixe *press-fit*.

---

## 4. Dicas de Aperto no PETG

1. **Faça a primeira rosca antes da montagem final:** passe o parafuso uma vez devagar no furo de PETG (dando meia volta para frente e um quarto para trás) para abrir os filetes limpos sem esquentar o plástico.
2. **Não force no final do curso:** como todos os parafusos `M2.5` têm trava-rosca azul e o PETG dá bastante atrito, pare assim que a cabeça encostar firme — não precisa apertar como se fosse metal.
3. **Ordem prática na base/topo:** encaixe as **travas borboleta (`17A`–`17P`)** juntando `01A+01B` e `02A+02B` (o colar das fans já tem recorte de `12 mm` bem sobre elas!) e depois basta clicar as 4 ventoinhas de `120 mm` nas garras *snap-fit*.
