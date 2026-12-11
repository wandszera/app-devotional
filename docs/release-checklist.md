# Checklist de prontidão do app

Este arquivo acompanha apenas trabalho confirmado no código ou por uma validação registrada. Atualize o estado ao concluir cada fase.

Legenda: `[x]` concluído · `[-]` em andamento · `[ ]` pendente · `[!]` depende de configuração externa

## Concluído

- [x] Estrutura Flutter e API FastAPI para autenticação, devocional diário, progresso e administração.
- [x] Catálogo local de setembro de 2026 com 30 datas, referências do Evangelho, celebrações e reflexões breves.
- [x] Espaço local para homilia e anotação pessoal no leitor.
- [x] Cache local para conteúdo, progresso e constância.
- [x] Fluxo de leitura concluída offline com tentativa de sincronização posterior.
- [x] Preservar registros de leitura offline até a sincronização, mesmo depois da virada do dia (testes em `mobile/test/sincronizacao_offline_integracao_test.dart` e `mobile/test/ciclo_offline_completo_test.dart`; sem teste em aparelho).
- [x] Testes de integração para calendário, catálogo e sincronização offline (`mobile/test/sincronizacao_offline_integracao_test.dart`; comparam os dados das duas telas, sem teste de widget).

## Em andamento

- [-] Integrar Calendário Litúrgico e biblioteca de Orações à versão principal.
- [-] Usar o catálogo de setembro como fonte única também para o Calendário.

## Pendente para o produto ficar pronto

- [ ] Revisão editorial das referências, celebrações e reflexões de setembro.
- [ ] Definir fonte licenciada ou autorização para mostrar texto bíblico completo dentro do app.
- [ ] Processo editorial para publicar os meses seguintes.
- [-] Ajustes de acessibilidade: contraste auditado em `docs/acessibilidade-contraste.md` (decisões de cor pendentes); tamanho de texto testado em 1,0x, 1,5x e 2,0x nas telas Hoje, Progresso e Calendário (`mobile/test/escala_texto_test.dart`), sem captura visual; rótulos para leitor de tela nessas telas (`mobile/test/leitura_tela_test.dart`), sem teste com TalkBack ou VoiceOver em aparelho.
- [ ] Teste completo em Android: instalação limpa, login, leitura, anotação, favorito, conclusão, reinício e modo avião.
- [ ] Recuperação de acesso, exclusão de conta e informações de privacidade.
- [ ] Identidade definitiva do Android, assinatura de produção e versão de lançamento.
- [ ] Publicar e monitorar o backend de produção.

## Depende de configuração externa

- [!] Login Google: concluir a configuração do Firebase, clientes OAuth e credenciais do servidor.
- [!] Lembretes reais no Android/iOS: configurar SDK nativo, permissão, token do dispositivo e serviço de envio.
- [!] Publicação na loja: conta de desenvolvedor, política de privacidade, materiais gráficos e revisão da loja.
