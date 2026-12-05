# Rotina automática — Semente (app_devocional)

Controle da tarefa agendada que roda de hora em hora: cada execução faz **uma** etapa da fila,
marca como concluída e deixa a próxima preparada. Branch de trabalho: `rotina/semente`.

## Estado
- Em andamento: (nenhuma)
- Última execução: 2026-12-05 (UTC) — A03 concluída: contraste auditado em `docs/acessibilidade-contraste.md`, com teste novo (`mobile/test/acessibilidade_contraste_test.dart`) e nenhuma cor alterada. Anterior: 2026-12-04 (UTC) — S01 concluída: `mobile/android/app/build.gradle.kts` lê `mobile/android/key.properties` (ignorado pelo git) e cria o signingConfig `release`; sem o arquivo, continua com a chave debug (uso local). Nenhum segredo no repo; applicationId e namespace não mudaram (dependem de D01/A02). C01-L17 foi para "Bloqueadas" (falta o tom do Wanderson).
- Testes (A03): `pytest` 43 passou; `flutter analyze` sem issues; `flutter test` 73 passou (Flutter 3.41.9, mesmo do CI).
- Testes (S01): `flutter test` 71 passou na época. O Gradle não foi executado (sem Android SDK neste ambiente): o `build.gradle.kts` não foi compilado nem gerou AAB.

## Próxima etapa preparada
**A04 — Escala de fonte (texto grande) nas telas principais.** Teste de widget com `textScaler` de 1,5 e 2,0 no card Hoje, Progresso e Calendário, registrando overflow e texto cortado. Só testes e correções de layout que não mudem cor nem texto; o que depender de decisão de design vai para "Bloqueadas". Fonte: item de tamanho de texto do `docs/release-checklist.md`, ainda pendente.

Para o Wanderson:
(a) S01 está no código, mas falta o passo manual do roteiro: gerar a chave de upload no seu PC e criar `mobile/android/key.properties` (passos 1 e 2 de `docs/roteiro-assinatura-aab.md`). Sem o arquivo o AAB sai com a chave debug, e a Play recusa. Conferir depois com `flutter build appbundle --release`, porque o Gradle não foi executado aqui.
(b) O applicationId continua `com.example.app_devocional_mobile`. Trocar depende de D01/A02 e precisa acontecer antes do primeiro upload.
(c) Decidir o tom do Domingo de Ramos (21/03), da Semana Santa (22/03 a 27/03) e do Tríduo Pascal antes de C01-L17 (em "Bloqueadas").
(d) Revisar os lotes 9 a 16 (D04). No lote 16: 18/03 (Jo 8,51-59, a afirmação sobre Abraão) precisa de confirmação de tom; 19/03 é festa de São José, com tom de festa e sem devoção extra; 20/03 descreve o medo que afasta, sem atribuir a decisão a nenhum grupo.
(e) Confirmar se a Quaresma segue no formato do Tempo Comum (padrão adotado) ou ganha tom próprio.
(f) Conferir na CNBB as referências dos lotes 3 a 16, porque o site não pode ser lido por aqui.
(g) Cores de contraste (A03, `docs/acessibilidade-contraste.md`): decidir o tom do título litúrgico no card Hoje (no claro, 4,15:1 no fim do gradiente; precisa de 4,5:1), o dourado claro do tema escuro (2,25:1 como texto) e o contorno de campos de texto e interruptor (1,61:1 no claro; mínimo 3:1). A rotina não muda cor sem sua decisão.

## Regras rápidas
- Uma etapa por execução. Etapa "em andamento" há menos de 50 min = outra execução trabalhando: não fazer nada.
- Nunca decidir D01–D08 pelo Wanderson; etapa bloqueada por decisão vai para "Bloqueadas" e a rotina pega a próxima livre.
- Texto bíblico: só referência (D05). Reflexões são rascunho para revisão humana; não entram no CSV sem aprovação.
- `pytest` e `flutter analyze` + `flutter test` (mobile/) passando antes de cada commit.

## Fila (em ordem)
- A04 — Escala de fonte (texto grande) nas telas principais. Escopo e critério: ver "Próxima etapa preparada".

## Bloqueadas (esperando decisão do Wanderson)
- C01-L17 em diante — Reflexões do Domingo de Ramos, Semana Santa e Tríduo (21/03/2027 em diante): falta o tom confirmado pelo Wanderson ("Para o Wanderson", item (a)). Bloqueada em 2026-12-04 (UTC).
- A02 applicationId e novo app Firebase — D01 (nome final) e D06 (domínio).
- gen_site real (privacidade/exclusão de conta) — D06.
- Reflexões no CSV — D04 (revisor) e revisão do lote 1.
- Texto bíblico completo — D05.
- Cores de contraste (A03) — decisão de cor do Wanderson, item (g) de "Para o Wanderson".

## Histórico
- **A03 — Contraste de texto (WCAG AA)** — concluída 2026-12-05 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `0a674a4`).
  - Arquivos: `docs/acessibilidade-contraste.md` (novo: método, 15 pares de texto que passam, pontos que pedem decisão); `mobile/test/acessibilidade_contraste_test.dart` (novo, 2 testes: pares de texto que passam nos temas claro e escuro, mínimo 4,5:1); `docs/release-checklist.md` (item de acessibilidade marcado como em andamento). Nenhuma cor de `app_palette.dart` foi alterada.
  - Testes: `pytest` 43 passou; `flutter analyze` sem issues; `flutter test` 73 passou (71 + 2 novos), Flutter 3.41.9.
  - Não validado: captura visual; escala de fonte e leitor de tela (ficam para A04 e etapa seguinte).
  - Ambiente: `add_repo` não estava disponível; o push direto na `rotina/semente` funcionou (checado com dry-run antes). O `gh` tinha token inválido, mas o git autenticou. O SDK do Flutter ficou em `scratchpad` (fora do repo) e liberei esse caminho em `safe.directory` do git global.
  - Pendências: decisões de cor (item (g) em "Para o Wanderson").
- **S01 — Assinatura do AAB (parte do código)** — concluída 2026-12-04 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `8107b44`).
  - Arquivo: `mobile/android/app/build.gradle.kts`. Lê `mobile/android/key.properties` e cria o signingConfig `release` (alias, senhas e `storeFile`). Sem o arquivo, o release continua com a chave debug, como antes. Nenhum segredo, keystore, `google-services.json` ou `firebase_options.dart` real entrou no repo (conferido com `git check-ignore`).
  - Testes: `pytest` 43 passou; `flutter analyze` sem issues; `flutter test` 71 passou (Flutter 3.41.9 baixado de `flutter_infra_release`, mesmo do CI).
  - Não validado: o Gradle não foi executado (sem Android SDK), então o `build.gradle.kts` não foi compilado nem gerou AAB. Conferir no PC do Wanderson com `flutter build appbundle --release`.
  - Pendências: passos 1 e 2 do roteiro (keystore e key.properties) são manuais; SHA no Firebase depois do primeiro AAB; applicationId (D01/A02).
  - Ferramenta: `add_repo` não estava disponível nesta sessão; o clone existente e o push direto na `rotina/semente` funcionaram. A `main` já era ancestral da branch (merge não necessário; checado após `git fetch --unshallow`).
- **C01-L16 — Reflexões da Quaresma, lote 16 (15/03/2027–20/03/2027; 21/03 pendente)** — concluída 2026-12-03 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `6a5d44e`). Arquivo `docs/reflexoes-rascunho-quaresma-lote16.md` com 6 rascunhos de ~120 palavras cada. Testes: `pytest` 43 passou; Flutter não rodado (só `.md`). Pendências: tom do 21/03 e da Semana Santa; tom de 18/03; conferência na CNBB; revisão D04.
- **C01-L15 — Reflexões da Quaresma, lote 15 (08/03/2027–14/03/2027)** — concluída 2026-12-02 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `e4d2f0a`).
  - Arquivos: `docs/reflexoes-rascunho-quaresma-lote15.md` (novo; 7 textos de 98 a 132 palavras: 08/03 Jo 4,43-54; 09/03 Jo 5,1-16; 10/03 Jo 5,17-30; 11/03 Jo 5,31-47; 12/03 Jo 7,1-2.10.25-30; 13/03 Jo 7,40-53; 14/03 Jo 12,20-33 · 5º Domingo da Quaresma, Ano B). Mesmo formato dos lotes anteriores; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Decisão padrão (não é D01–D08): Quaresma no formato do Tempo Comum, sem regra de jejum ou abstinência (mantida).
  - Testes: `pytest` passou (43 testes, Python 3.13 local). `flutter analyze`/`flutter test` não rodados (só `.md`). Nenhuma das sete referências aparece nos lotes 1 a 14 (conferido) e nenhum texto usa "os judeus".
  - Merge: `origin/main` já é ancestral da `rotina/semente`; nenhum merge necessário. O "unrelated histories" apareceu só porque o clone estava raso (`--depth=50`); após `git fetch --deepen=400`, o merge-base foi encontrado e a `main` não tinha commits faltando.
  - Ferramenta: `add_repo` não estava disponível nesta sessão; o clone existente e o push direto na `rotina/semente` funcionaram.
  - Cuidados de conteúdo: 11/03 a 13/03 são debates de Jesus, sem culpar grupos; 13/03 volta a Nicodemos (07/03, lote 14) com outro ângulo (escutar antes de julgar); 14/03 não usa a imagem do grão de trigo (versículo mais conhecido); 12/03 (origem de Jesus, tempo de Deus) é diferente de 01/03 (lote 14, "conhecer demais").
  - Pendências: conferência CNBB não feita (site por JavaScript); tamanho de 09/03 e 10/03; tom de 10/03; revisão humana (D04).
- **C01-L14 — Reflexões da Quaresma, lote 14 (01/03/2027–07/03/2027)** — concluída 2026-11-30 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `3ce8cf4`).
  - Arquivos: `docs/reflexoes-rascunho-quaresma-lote14.md` (novo; 7 textos de 108 a 120 palavras: 01/03 Lc 4,24-30; 02/03 Mt 18,21-35; 03/03 Mt 5,17-19; 04/03 Lc 11,14-23; 05/03 Mc 12,28b-34; 06/03 Lc 18,9-14; 07/03 Jo 3,14-21 · 4º Domingo da Quaresma, Ano B). Mesmo formato dos lotes anteriores; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Decisão padrão (não é D01–D08): Quaresma no formato do Tempo Comum, sem regra de jejum ou abstinência (mantida).
  - Testes: não rodados (só `.md` novo). Última validação de código: T04d.
  - Cuidados de conteúdo: 04/03 é texto de polêmica (não nomeia quem acusou); 06/03 trata o fariseu com respeito; 07/03 não cita Jo 3,16; 03/03 (Mt 5,17-19) tem ângulo diferente de 19/02 e 20/02 (Mt 5, lote 12); 02/03 trata do perdão pelo ângulo da dívida, diferente de 16/02 (Mt 6,7-15, lote 12).
  - Pendências: conferência CNBB não feita (site carrega por JavaScript); tom de 01/03, 04/03 e 06/03; textos mais longos que os lotes 2 a 11; revisão humana (D04).
- **C01-L13 — Reflexões da Quaresma, lote 13 (22/02/2027–28/02/2027)** — concluída 2026-11-29 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `fa1ea77`).
  - Arquivos: `docs/reflexoes-rascunho-quaresma-lote13.md` (novo; 7 textos de 99 a 127 palavras: 22/02 Mt 16,13-19; 23/02 Mt 23,1-12; 24/02 Mt 20,17-28; 25/02 Lc 16,19-31; 26/02 Mt 21,33-43.45-46; 27/02 Lc 15,1-3.11-32; 28/02 Jo 2,13-25 · 3º Domingo da Quaresma, Ano B). Mesmo formato do lote 12; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Decisão padrão (não é D01–D08): Quaresma no formato do Tempo Comum, sem regra de jejum ou abstinência (mantida).
  - Testes: não rodados (só `.md` novo). Nenhuma das sete referências repete lote anterior nem o calendário fora da Quaresma.
  - Pendências: conferência CNBB não feita (site por JavaScript); tom de 23/02 e 26/02 (lideranças religiosas e vinhateiros, sem antijudaísmo); 22/02 (primado de Pedro, sem polêmica); 27/02 é o texto mais longo (127 palavras); revisão humana (D04).
- **C01-L12 — Reflexões da Quaresma, lote 12 (15/02/2027–21/02/2027)** — concluída 2026-11-28 (UTC). A marcação "em andamento" foi enviada antes do trabalho (commit `0af9614`).
  - Arquivos: `docs/reflexoes-rascunho-quaresma-lote12.md` (novo; 7 textos: 15/02 Mt 25,31-46; 16/02 Mt 6,7-15; 17/02 Lc 11,29-32; 18/02 Mt 7,7-12; 19/02 Mt 5,20-26; 20/02 Mt 5,43-48; 21/02 Mc 9,2-10 · 2º Domingo da Quaresma, Ano B). Mesmo formato dos lotes anteriores; sem texto bíblico citado; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Decisão padrão (não é D01–D08): Quaresma no formato do Tempo Comum, sem regra de jejum ou abstinência.
  - Testes: não rodados (só `.md` novo). Nenhuma das sete referências aparece nos lotes anteriores.
  - Pendências: conferência CNBB não feita (site por JavaScript); tom do juízo (15/02) e de Nínive (17/02); 16/02 não cita a oração, só o tema; textos ~100 a 120 palavras; revisão humana (D04).
  - Merge: a branch já continha a `main` (sem merge necessário). O histórico local estava raso (`--depth=50`) e foi aprofundado para comparar com a `main`.
- **C01-L11 — Reflexões do Tempo Comum e início da Quaresma, lote 11 (08/02/2027–14/02/2027)** — concluída 2026-11-28 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-tempo-comum-lote11.md` (novo; 7 textos de ~90 palavras: 08/02 Mc 6,53-56; 09/02 Mc 7,1-13; 10/02 Mt 6,1-6.16-18 · Quarta-feira de Cinzas; 11/02 Lc 9,22-25; 12/02 Mt 9,14-15; 13/02 Lc 5,27-32; 14/02 Mc 1,12-15 · 1º Domingo da Quaresma, Ano B). Mesmo formato dos lotes anteriores; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Decisão padrão (não é D01–D08): Quaresma no formato do Tempo Comum, sem regra de jejum ou abstinência; 12/02 tem nota de saúde no jejum.
  - Testes: não rodados (só `.md` novo). Nenhuma das sete referências repete lote anterior.
  - Pendências: conferência CNBB não feita (site por JavaScript); tom de 09/02 (fariseus); tom de 12/02 (jejum); confirmar formato da Quaresma (D04/revisão humana).
- **C01-L10 — Reflexões do Tempo Comum, lote 10 (01/02/2027–07/02/2027)** — concluída 2026-11-27 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-tempo-comum-lote10.md` (novo; 7 textos de ~95 palavras: 01/02 Mc 5,1-20; 02/02 Lc 2,22-40 · Apresentação do Senhor; 03/02 Mc 6,1-6; 04/02 Mc 6,7-13; 05/02 Mc 6,14-29; 06/02 Mc 6,30-34; 07/02 Mc 1,29-39 · 5º Domingo do Tempo Comum, Ano B). Mesmo formato dos lotes 2 a 9; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo). A marcação "em andamento" foi enviada antes do trabalho (commit 5d79393).
  - Pendências: conferência CNBB não feita (site carrega por JavaScript); 02/02 repete Lc 2,22-40 (lote 5); 07/02 repete Mc 1,29-39 (lote 7); 05/02 trata de violência sem descrever a cena; 01/02 é texto longo e a reflexão trata da libertação sem detalhes; revisão humana (D04).
- **C01-L9 — Reflexões do Tempo Comum, lote 9 (25/01/2027–31/01/2027)** — concluída 2026-11-26 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-tempo-comum-lote9.md` (novo; 7 textos de 84 a 105 palavras: 25/01 Mc 16,15-18 · Festa da Conversão de São Paulo; 26/01 Lc 10,1-9; 27/01 Mc 4,1-20; 28/01 Mc 4,21-25; 29/01 Mc 4,26-34; 30/01 Mc 4,35-41; 31/01 Mc 1,21-28 · 4º Domingo do Tempo Comum, Ano B). Mesmo formato dos lotes 2 a 8; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB não feita (site carrega por JavaScript); Mc 16,9-20 (final longo de Marcos) em 25/01; "setenta e dois" x "setenta" em 26/01; 27/01 trata do convite, não da parábola inteira; 31/01 repete Mc 1,21-28 de 12/01 (lote 7); revisão humana (D04).
- **C01-L8 — Reflexões do Tempo Comum, lote 8 (18/01/2027–24/01/2027)** — concluída 2026-11-25 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-tempo-comum-lote8.md` (novo; 7 textos: 18/01 Mc 2,18-22; 19/01 Mc 2,23-28; 20/01 Mc 3,1-6; 21/01 Mc 3,7-12; 22/01 Mc 3,13-19; 23/01 Mc 3,20-21; 24/01 Mc 1,14-20 · 3º Domingo do Tempo Comum, Ano B). Mesmo formato dos lotes 2 a 7; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB das referências não feita (site carrega por JavaScript); 24/01 repete Mc 1,14-20 de 11/01; tom sobre fariseus e sábado (18/01 a 20/01); tradução de "fora de si" em 23/01; tamanho ~105 palavras por texto; revisão humana (D04).
- **C01-L7 — Reflexões do Tempo Comum, lote 7 (11/01/2027–17/01/2027)** — concluída 2026-11-24 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote7.md` (novo; 7 textos: 11/01 Mc 1,14-20; 12/01 Mc 1,21b-28; 13/01 Mc 1,29-39; 14/01 Mc 1,40-45; 15/01 Mc 2,1-12; 16/01 Mc 2,13-17; 17/01 Jo 1,35-42 · 2º Domingo do Tempo Comum, Ano B). Mesmo formato dos lotes 2 a 6; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB das referências não feita (site carrega por JavaScript); 14/01 repete o episódio do leproso de 08/01 (lote 6, Lc 5,12-16); ano litúrgico de 17/01 (Ano B) a conferir; sensibilidade de 12/01 e 15/01; tamanho ~80 palavras por texto; revisão humana (D04).
- **C01-L6 — Reflexões do Advento/Natal, lote 6 (05/01/2027–10/01/2027)** — concluída 2026-11-24 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote6.md` (novo; 6 textos: 05/01 Mc 6,34-44; 06/01 Mc 6,45-52; 07/01 Lc 4,14-22a; 08/01 Lc 5,12-16; 09/01 Jo 3,22-30; 10/01 Mc 1,7-11 · Batismo do Senhor). Mesmo formato dos lotes 2 a 5; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB das referências não feita (site carrega por JavaScript); 10/01 é festa e domingo, conferir a referência; revisão humana (D04); tamanho ~90 palavras por texto.
- **C01-L5 — Reflexões do Advento/Natal, lote 5 (29/12/2026–04/01/2027)** — concluída 2026-11-24 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote5.md` (novo; 7 textos: 29/12 Lc 2,22-35; 30/12 Lc 2,36-40; 31/12 Jo 1,1-18; 01/01 Lc 2,16-21 (Santa Maria, Mãe de Deus); 02/01 Jo 1,19-28; 03/01 Mt 2,1-12 (Epifania); 04/01 Mt 4,12-17.23-25). Mesmo formato dos lotes 2 a 4; sem texto bíblico; cada texto termina com pergunta e passo prático. Referências copiadas do CSV. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB das referências não feita (site carrega por JavaScript); sobreposição com o lote 4 (31/12 e 01/01); transferência da Epifania para o domingo (03/01); tamanho ~90 palavras por texto; revisão humana (D04).
- **C01-L4 — Reflexões do Advento/Natal, lote 4 (22/12–28/12)** — concluída 2026-11-24 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote4.md` (novo; 7 textos: 22/12 Lc 1,46-56; 23/12 Lc 1,57-66; 24/12 Lc 1,67-79 e Lc 2,1-14; 25/12 Jo 1,1-18 e Lc 2,15-20; 26/12 Mt 10,17-22; 27/12 Lc 2,22-40; 28/12 Mt 2,13-18). Mesmo formato dos lotes 2 e 3; sem texto bíblico; cada texto termina com pergunta e passo prático. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferência CNBB das referências não feita (a página inicial responde HTTP 200, mas o conteúdo é carregado por JavaScript); título de 26/12 no CSV ("Tempo do Natal") pode precisar ser "Santo Estêvão"; revisão humana (D04); sensibilidade de Mt 2,13-18 e Mt 10.
- **C01-L3 — Reflexões do Advento, lote 3 (15/12–21/12)** — concluída 2026-11-24 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote3.md` (novo; 7 textos: 15/12 Mt 21,28-32; 16/12 Lc 7,19-23; 17/12 Mt 1,1-17; 18/12 Mt 1,18-24; 19/12 Lc 1,5-25; 20/12 Lc 1,26-38; 21/12 Lc 1,39-45). Mesmo formato do lote 2; sem texto bíblico; cada texto termina com pergunta e passo prático. CSV, catálogo e código não mudaram.
  - Testes: não rodados (só `.md` novo).
  - Pendências: conferir as 7 referências na Liturgia Diária CNBB (não foi possível abrir o site nesta rodada); revisão humana (D04); decidir sobre a repetição de trechos com o lote 2 (20/12 e 21/12).
- **T04d — Modo escuro, lote 5 (entrada/admin)** — concluída 2026-11-24 (UTC), commit `b89c6c5`.
  - Arquivos (4): `onboarding_page.dart` e `login_page.dart` (`AppColors.ivory` do gradiente → `context.palette.bg`; import de `app_theme.dart` removido, sem uso restante); `widgets/cross_ornament.dart` (`CrossMark.color` agora opcional, padrão `context.palette.gold`; `OrnamentDivider` usa `context.palette.goldLight`); `admin_due_notification_list_item.dart` (ícone → `palette.primary`, texto → `palette.muted`; `const` removido só nesses dois pontos).
  - Visual: os valores trocados são exatamente os de `AppPalette.light`, então o tema claro não muda.
  - Não migrado de propósito (decisão pendente, item (i) acima): `Colors.white` de cartões do admin e de `notification_prompt_page`; `Colors.red`/`Colors.green` do status do admin e de `login_page`/`notification_prompt_page`; `Colors.white` de `login_page` (168); `F9F1DF` de `notification_prompt_page` (160).
  - Testes: `flutter analyze` sem issues (Flutter 3.41.9, mesmo do CI; antes havia 2 `unused_import` e 2 `prefer_const_constructors`, corrigidos); `flutter test` 71 passou. Backend não tocado; pytest não rodado.
  - Pendências: captura visual de login, onboarding e admin em claro e escuro (não feita).
- **T04c — Modo escuro, lote 3 (Leitor/Orações/Calendário)** — concluída 2026-11-24 (UTC), sem mudança de código.
  - Auditoria: `devotional_reader_page`, `gospel_reader_page`, `prayer_detail_page`, `prayers_tab` e `liturgical_calendar_tab` já usam `Theme.of(context).colorScheme` desde a T02, e `AppTheme.dark()` já define esses roles. Não há `AppColors.x` nem literal com token exato em `AppPalette` nesses arquivos.
  - Literais que sobraram e não foram tocados (sem token exato; trocar mudaria o tema claro ou exige decisão): `devotional_reader_page` `F9F1DF` (linha 44), `Colors.white` nos cartões (262) e no botão flutuante (215), `Colors.black87`/`black` nos ícones; `gospel_reader_page`, `prayer_detail_page`, `prayers_tab` e `liturgical_calendar_tab` com `Colors.redAccent` nos favoritos; `liturgical_calendar_tab` `Colors.white` no dia com Evangelho (225). Entram na lista de decisões da T04d.
  - Testes: não rodados nesta etapa, porque nenhum arquivo de código mudou. Última validação: T04b (`flutter analyze` sem issues; `flutter test` 71 passou).
  - Pendências: captura visual do Leitor e do Calendário em claro e escuro (não feita); decisão sobre `Colors.white` de cartões e favoritos.
- **T04b — Modo escuro, lote 2 (Hoje)** — concluída 2026-11-24 (UTC).
  - Arquivos (4): `hero_card.dart` (`AppColors.gold`/`goldLight` → `context.palette.gold`/`goldLight`; import de `app_theme` trocado por `app_palette`; `const TextStyle` virou `TextStyle`); `habit_coach_card.dart` e `habit_status_card.dart` (`_paletteForTone` recebe `AppPalette`; `0xFFF6EBD0` → `goldSoft`, `0xFFEAF3EC` → `successSoft`); `completion_feedback_dialog.dart` (`_palette` recebe `AppPalette`; `0xFFEAF3EC` → `successSoft`).
  - Não migrado (sem token em `AppPalette`; trocar por um valor aproximado mudaria o tema claro): `retention_primitives` (`EAF4FF`, `F9F1DF`, `E8F7EC`, `2D6C45`), `milestone_banner` (`F9F1DF`), `daily_mission_card` (`E9F7ED`, `Colors.green`), `habit_coach_card` (`E7F6EA`, `D6EEDB`, `2E6B45`, `254C36`, `E6F0E8`, `D3E4D8`), `habit_status_card` (`EAF6EC`, `2E6B45`, `355640`, `F9F1DF`), `completion_feedback_dialog` (`F9F1DF`). `metric_card` já usava só `ColorScheme`: sem mudança.
  - Visual: claro idêntico (os valores trocados são exatamente os de `AppPalette.light`). Captura visual não feita.
  - Testes: `flutter analyze` sem issues; `flutter test` 71 passou (Flutter 3.41.9). Backend não tocado; pytest não rodado.
  - Pendências: decidir tokens para os pastéis não migrados (ver "Para o Wanderson" acima); a etapa original previa migrar os 8 arquivos inteiros, mas só os valores com token exato foram trocados, para não alterar o tema claro.
- **T04a — Modo escuro, lote 4 (Progresso/Ajustes/Perfil)** — concluída 2026-11-24 (UTC). A T04 original foi dividida em T04a (lote 4, feito), T04b, T04c e T04d.
  - Arquivos: `progress_insight_card.dart` (`Colors.white` 0.84 → `palette.surface` 0.84), `progress_calendar_card.dart` (dia concluído → `palette.onPrimary`), `progress_badges_widget.dart` (selo bloqueado: `grey.shade200/400/500` → `surfaceSoft`/`borderStrong`/`muted`; branco → `onPrimary`; sombra preta mantida), `progress_history_list_item.dart` (`tileColor` → `palette.surface`), `settings_account_card.dart` (inicial do avatar → `onPrimary`; bio `black 0.6` → `muted`), `profile_page.dart` (spinner do botão → `onPrimary`), `mobile/lib/src/theme/app_palette.dart` (`context.palette` agora cai para `AppPalette.light` quando o tema não tem a extensão; antes lançava null-check e quebrava 3 testes de `app_shell_test.dart` que montam `ThemeData` cru).
  - Visual: claro quase idêntico. Diferenças pequenas: cinzas dos selos bloqueados ficam quentes e mais escuros; bio do perfil e pílula do insight usam tons da paleta.
  - Mantidos de propósito (sem token ainda): vermelhos de logout e erro (`redAccent`, `red.shade700`, `Colors.red`), verde do snackbar `4D7C4A` (`home_feedback`), default `Colors.white` de `home_form_widgets`. Ficam para a T04d.
  - Testes: `flutter analyze` sem issues; `flutter test` 71 passou (Flutter 3.41.9, mesmo do CI). Backend não tocado; pytest não rodado nesta etapa.
  - Pendências: captura visual não feita (Progresso e Ajustes em claro e escuro); não foi adicionado teste específico para o fallback de `context.palette`.
- **T03 — Modo escuro, parte 1 (AppPalette, sem ativar)** — concluída 2026-11-24 (2026-11-24 UTC).
  - Arquivos: `mobile/lib/src/theme/app_palette.dart` (novo: `AppPalette extends ThemeExtension` com os 18 tokens do plano, fábricas `light` (valores de `AppColors`) e `dark` (proposta da tabela), `copyWith`, `lerp`, e `context.palette`); `mobile/lib/src/theme/app_theme.dart` (`light()` e `dark()` agora usam um `_build` comum que lê a paleta; `AppPalette` entra em `extensions`; `AppColors` continua ali); `mobile/test/app_theme_test.dart` (novo, 3 testes da paleta).
  - Visual: `AppTheme.light()` mantém os mesmos valores (a `AppPalette.light` é cópia de `AppColors`); `themeMode` continua claro em `app.dart`, que não foi alterado. `AppTheme.dark()` existe mas não é usado.
  - Testes: `flutter analyze` sem issues; `flutter test` 71 passou (Flutter 3.41.9). Backend não alterado; pytest não rodado nesta etapa.
  - Pendências: captura visual não feita. Os testes não montam `AppTheme` porque o Google Fonts tenta baixar fontes pela rede e quebra o teste sem internet; a montagem do tema foi validada só pelo analyze, então confirmar no app (T04 mexe nisso de novo). Tokens escuros `goldLight`, `success` e `successSoft` são palpites por analogia e pedem aprovação.
- **T02 — ColorScheme (parte 2)** — concluída 2026-11-24 (UTC).
  - Arquivos (17): em `features/home/`: `devotional_reader_page`, `retention_primitives`, `settings_account_card`, `progress_insight_card`, `progress_calendar_card`, `progress_badges_widget`, `liturgical_calendar_tab`, `gospel_reader_page`, `push_sdk_info_card`, `prayer_detail_page`, `prayers_tab`, `progress_history_list_item`, `weekday_label`, `settings_reminder_form`; `features/auth/login_page.dart`; `features/onboarding/onboarding_page.dart` e `notification_prompt_page.dart`. Mesmo critério da T01: só valores que batem exatamente com `AppTheme.light()` viraram role do ColorScheme (`0xFF3E6B52`→`primary`, `0xFF1F3A2C`→`onPrimaryContainer`, `0xFF26211C`→`onSurface`, `0xFF5E584E`→`onSurfaceVariant`, `0xFFB8893B`/`AppColors.gold`→`secondary`, `0xFFF4EEE2`→`surfaceContainerHighest`, `0xFFE6DCC8`/`AppColors.sand`→`outlineVariant`, `AppColors.sandDeep`→`outline`, `0xFFF6EBD0`→`secondaryContainer`, `0xFFF6E3E4`→`tertiaryContainer`, `AppColors.surface`/`0xFFFFFDF8`→`surface`). Onde havia `const`, o `const` do pai foi removido. `_tonePalette` (retention_primitives) passou a receber o ColorScheme. Quatro imports de `app_theme.dart` ficaram sem uso e foram removidos.
  - Sem mudança visual pretendida: os valores são os mesmos da paleta; nenhuma API, widget ou tela mudou de comportamento.
  - Não migrado (sem role equivalente ou fica para a parte de modo escuro): pastéis `0xFFEAF4FF`, `0xFFF9F1DF`, `0xFFE8F7EC`, `0xFF2D6C45`, `AppColors.goldLight`, cor de erro `0xFF9C3040`; `Colors.white` (cartões, texto sobre gradiente, card de insight com alpha), `Colors.redAccent`/`Colors.red`/`Colors.grey`. Fora do escopo: `admin_*`, `profile_page`, `cross_ornament`, `home_form_widgets`.
  - Testes: `flutter analyze` sem issues; `flutter test` 68 passou (Flutter 3.41.9, mesmo do CI). Backend não alterado; pytest não rodado nesta etapa.
  - Pendências: captura visual não feita (Leitor, Calendário, Orações, Progresso, Ajustes e login conferidos só por análise de código e testes).
- **T01 — Cores para o ColorScheme (parte 1)** — concluída 2026-11-24 (UTC).
  - Arquivos (só `mobile/lib/src/features/home/`): `hero_card.dart`, `daily_mission_card.dart`, `habit_status_card.dart`, `habit_coach_card.dart`, `milestone_banner.dart`, `metric_card.dart`, `home_state_widgets.dart`, `home_feedback.dart` (erro usa `colorScheme.tertiary`), `completion_feedback_dialog.dart`. Nas paletas por tom, as funções `_paletteForTone`/`_palette` recebem `ColorScheme`. Mapeamento: `0xFF3E6B52`→`primary`, `0xFF1F3A2C`→`onPrimaryContainer`, `0xFF7A2E3A`→`tertiary`, `0xFFF4EEE2`→`surfaceContainerHighest`, `0xFFB8893B`→`secondary`, `0xFFE6DCC8`→`outlineVariant`; `Colors.white`→`onPrimary` (texto sobre gradiente) ou `surface` (cartões); `AppColors.surface/sand`→`surface/outlineVariant`. Imports `app_theme.dart` não usados removidos.
  - Mudança visual intencional e pequena: cartão "Missão do dia" e pílula do coach deixam de ser branco puro e viram o creme `surface` do tema.
  - Não migrado (sem role equivalente, fica para T03): tons pastel das paletas por tom, `0xFFF9F1DF`, `0xFFE9F7ED`, `0xFF4D7C4A` (snackbar de sucesso), `AppColors.gold/goldLight` do hero.
  - Testes: `flutter analyze` sem issues; `flutter test` 68 passou (Flutter 3.41.9). Backend não alterado; pytest não rodado nesta etapa.
  - Pendências: conferência visual do card Hoje (não fiz captura com Playwright nesta rodada).
- **C01-L2 — Reflexões do Advento, lote 2 (08–14/12)** — concluída 2026-11-23 (UTC).
  - Arquivos: `docs/reflexoes-rascunho-advento-lote2.md` (novo; 7 textos, 08/12 Imaculada Conceição e 13/12 Gaudete incluídos). Mesmo formato do lote 1: rascunho, sem texto bíblico, cada texto termina com pergunta e passo prático. Referências copiadas do `docs/calendario-editorial-2026-12-a-2027-03.csv` (já conferidas na Liturgia Diária das Edições CNBB no C01). CSV, catálogo e código não mudaram.
  - Testes: não rodados nesta etapa, pois só um arquivo `.md` novo foi criado (nenhum código, API ou teste tocado).
  - Pendências: revisão humana (D04) de sensibilidade teológica e tamanho; confirmar as referências do 08/12 e do 13/12 contra a página da CNBB antes de colar no CSV.
- **U02 — Card "Hoje"** — concluída 2026-11-22 (UTC).
  - Arquivos: `mobile/lib/src/features/home/today_support.dart` (novo `TodaySupport.formatDayPtBr`: "2026-11-19" → "19 de novembro"; devolve o texto original se não for ISO); `hero_card.dart` (campos opcionais `liturgicalTitle` e `gospelReference`, exibidos só quando preenchidos: título litúrgico em itálico dourado e "Evangelho: <referência>" entre o ornamento e o corpo); `today_devotional_preview.dart` (passa a data formatada e os dois campos); `mobile/test/today_devotional_preview_test.dart` (novo, 4 testes).
  - Backend e contrato da API não mudaram (o endpoint já devolvia `liturgical_title` e `gospel_reference`).
  - Testes: `flutter analyze` sem issues; `flutter test` 68 passou (64 antigos + 4 novos); `pytest` 43 passou. Não fiz captura visual (build web + Playwright) nesta etapa.
  - Pendências: conferência visual no aparelho/web (layout do card com título litúrgico longo); demais telas que mostram data ISO (ex.: histórico de progresso) continuam como estão, fora do escopo da U02.
- **U01 — Acentos nas telas** — concluída 2026-11-21 (UTC).
  - Arquivos: 26 arquivos em `mobile/lib` (telas home, onboarding, auth, `models/retention_models.dart`, `models/devotional_models.dart`, `services/push_sdk_bridge.dart`), só nos textos de UI; identificadores, chaves e valores de API ficaram iguais. Mojibake `â€¢` corrigido em `admin_delivery_list_item.dart` e `admin_due_notification_list_item.dart`. `mobile/test/app_shell_test.dart`: 3 expectativas de texto atualizadas ("Próximo marco 3", "Status do hábito", "4 dias na última semana").
  - Testes: `flutter analyze` sem issues; `flutter test` 64 passou (Flutter 3.41.9); `pytest` 43 passou (backend não alterado).
  - Pendências: fixtures de dados simulados em `app_shell_test.dart` continuam sem acento (não afetam o resultado); textos fora de `mobile/lib` (`mobile/web/`, `AndroidManifest.xml`) não foram revisados nesta etapa; comentário de documentação em `push_token_sync.dart` ficou sem acento (não é texto de UI).
- **N01 — Nome e oração** — concluída 2026-11-20 (UTC).
  - Arquivos: `mobile/lib/src/features/home/home_page.dart` (AppBar "Semente"), `mobile/lib/src/app.dart` (title "Semente – Catequese Diária"), `mobile/web/index.html` (title, apple-mobile-web-app-title "Semente", description), `mobile/web/manifest.json` (name, short_name "Semente", description), `mobile/android/app/src/main/AndroidManifest.xml` (android:label "Semente"), `mobile/lib/src/services/prayer_store.dart` (Suscipe, id `suscipe-santo-inacio`, categoria "Entrega", fonte "Exercícios, n. 234", tradução própria do latim), `mobile/test/prayer_library_test.dart` (3 itens).
  - Testes: `flutter analyze` sem issues; `flutter test` 64 passou (Flutter 3.41.9). Backend não alterado; pytest não rodado nesta etapa.
  - Pendências: revisar a tradução do Suscipe; confirmar o nome final (D01). Nada de `firebase_options.dart` foi commitado (a cópia do `.example` ficou local e ignorada).
- **F00 — Teste quebrado** — concluída 2026-11-19 (UTC).
  - Com o Flutter 3.41.9 do CI o teste de `app_shell_test.dart` já passava; o que quebrava o CI era o `flutter analyze` (info `unnecessary_import`: o import de `cupertino.dart` adicionado em 0892351 é redundante nessa versão, e o analyze sai com código 1 em infos).
  - Arquivos: `mobile/lib/src/theme/app_theme.dart` (remove import redundante); `admin_due_notification_list_item.dart`, `admin_delivery_list_item.dart`, `admin_devotional_list_item.dart`, `progress_history_list_item.dart` (ListTile com `tileColor` envolvido em `Material(type: MaterialType.transparency)`, que evita a asserção "ListTile background color… may be invisible" vista localmente).
  - Testes: pytest 43 passou; `flutter analyze` sem issues; `flutter test` 64 passou.
  - Pendências: se o Flutter local do Wanderson for mais antigo que 3.41.9 e reclamar de `CupertinoPageTransitionsBuilder`, atualizar o Flutter local (o CI é a referência). Mojibake `â€¢` no subtítulo da fila admin fica para a U01.
