# Contraste de texto — auditoria (A03)

Data: 2026-12-05 (UTC). Origem: item "Ajustes de acessibilidade" de `docs/release-checklist.md`, recorte de contraste.

## Método

- Razão de contraste WCAG 2.1 calculada sobre os valores hex de `mobile/lib/src/theme/app_palette.dart`.
- Texto normal: mínimo **4,5:1** (critério 1.4.3). Contorno de componente necessário para identificá-lo: mínimo **3:1** (critério 1.4.11).
- Cálculo feito com um script Python sobre os hex. O teste `mobile/test/acessibilidade_contraste_test.dart` confere, com `Color.computeLuminance()` do Flutter, os 15 pares de texto que passam, nos temas claro e escuro.
- Nenhuma cor foi alterada nesta etapa.

## Pares de texto que passam (mínimo 4,5:1)

| Par | Claro | Escuro (proposta) |
|---|---|---|
| Texto principal sobre fundo | 14,80 | 14,45 |
| Texto principal sobre cartão | 15,69 | 13,00 |
| Texto principal sobre superfície suave | 13,80 | 11,48 |
| Texto secundário sobre fundo | 6,53 | 7,94 |
| Texto secundário sobre cartão | 6,93 | 7,14 |
| Texto secundário sobre superfície suave | 6,10 | 6,31 |
| Verde (`primary`) sobre cartão | 6,02 | 6,44 |
| Verde sobre fundo | 5,68 | 7,16 |
| Texto sobre botão verde | 6,12 | 6,66 |
| Texto escuro sobre pílula verde | 10,37 | 9,42 |
| Texto sobre pílula verde clara | 13,39 | 10,16 |
| Texto sobre pílula dourada | 13,45 | 10,47 |
| Texto de sucesso sobre fundo de sucesso | 5,58 | 6,67 |
| Texto de erro sobre fundo de erro | 7,47 | 5,54 |
| Texto de erro sobre cartão | 9,06 | 6,24 |

## O que não passa — precisa de decisão de cor

1. **Título litúrgico do card Hoje (texto `goldLight` claro, `E7D3A3`)**. Fica sobre o gradiente do hero (`onPrimaryContainer` `1F3A2C` → `primary` `3E6B52`). Contraste de 8,38:1 no início do gradiente e **4,15:1** no fim, em texto de 14 pt itálico. Abaixo de 4,5:1. Opções: clarear o token para o texto do hero ou tratar o título como texto separado com outra cor.
2. **Título litúrgico no tema escuro (`goldLight` escuro, `6B5530`)**. Contraste de **2,25:1** sobre o cartão escuro (`1C241F`). Falha como texto. O token escuro é um palpite da T03 e precisa de um dourado claro antes de o tema escuro ser ativado.
3. **Contornos de campos de texto e trilha de interruptor (`borderStrong`)**. Usados em `app_theme.dart` (linha 236: contorno dos campos; linha 274: trilha do interruptor desligado). No tema claro, `D8C9A8` sobre cartão `FFFDF8` dá **1,61:1**; no escuro, `44544B` sobre `1C241F` dá **1,98:1**. Campo e interruptor precisam de contorno visível (critério 1.4.11, mínimo 3:1). Decisão: escurecer `borderStrong` no claro e clarear no escuro, ou usar outra cor só para o contorno dos componentes.
4. **Ícone de badge bloqueado (`progress_badges_widget.dart`, linha 111)**. Usa `borderStrong` sobre `surfaceSoft`: **1,42:1** no claro e **1,75:1** no escuro. O estado bloqueado hoje é comunicado só pela cor do ícone. Decisão: mesma do item 3, ou um texto/rótulo que informe o estado.
5. **Dourado (`gold`, `B8893B`) sobre cartão claro**: **3,09:1**. Passa como não-texto (mínimo 3:1), e hoje é usado em bordas e ornamentos. Só vira problema se passar a ser cor de texto. Fica como alerta para o uso futuro.

Bordas decorativas abaixo de 3:1 (`border` `E6DCC8` sobre cartão: 1,34:1 no claro; `33403A`: 1,46:1 no escuro) não exigem ajuste, porque não identificam nenhum componente. Ficam registradas para não serem confundidas com os itens 3 e 4.

## Fora do escopo desta etapa (continuam pendentes)

- Escala de fonte do sistema (texto grande): não testada.
- Leitor de tela (rótulos semânticos): não auditado.
- Contraste de foco de teclado e de texto sobre imagem: não auditado.
- Tema escuro: não está ativo (`app.dart` mantém o tema claro). As medidas do escuro são da proposta.
- Captura visual no navegador: não feita.

## Testes

- `flutter analyze`: sem issues.
- `flutter test`: 73 passaram (71 anteriores + 2 novos em `acessibilidade_contraste_test.dart`).
- `pytest`: 43 passaram (backend não alterado).
