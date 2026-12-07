import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';

import 'support/telas_de_teste.dart';

/// Leitura por tela (A05): botões e ícones com significado precisam de nome
/// para o leitor de tela. Confere só os rótulos; não muda texto visível nem cor.
void main() {
  // Garante que a guarda "nenhuma ação sem nome" funciona: senão passaria
  // sempre, sem olhar nada.
  testWidgets('guarda acusa botão de ícone sem nome', (tester) async {
    final semantica = tester.ensureSemantics();
    await pumpTela(
      tester,
      Center(
        child: IconButton(
          onPressed: () {},
          icon: const Icon(Icons.favorite_border),
        ),
      ),
    );
    final leitura = await _lerTelaRolando(tester);
    semantica.dispose();

    expect(leitura.semNome, isNotEmpty);
  });

  group('Hoje', () {
    testWidgets('favoritar devocional tem nome para o leitor de tela', (
      tester,
    ) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaHoje());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.nomes, contains('Adicionar aos favoritos'));
    });

    testWidgets('devocional favoritado diz que pode remover', (tester) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaHoje(favoritado: true));
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.nomes, contains('Remover dos favoritos'));
    });

    testWidgets('nenhuma ação fica sem nome', (tester) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaHoje());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.semNome, isEmpty);
    });
  });

  group('Progresso', () {
    testWidgets('dia do calendário diz se foi concluído', (tester) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaProgresso());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.nomes, contains('Dia 1, concluído'));
      expect(leitura.nomes, contains('Dia 4, não concluído'));
    });

    testWidgets('emblema diz se o marco foi conquistado ou está bloqueado', (
      tester,
    ) async {
      final semantica = tester.ensureSemantics();
      // Maior sequência = 9: marcos 3 e 7 conquistados, 14 bloqueado.
      await pumpTela(tester, telaProgresso());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.nomes, contains('Marco de 3 dias, conquistado'));
      expect(leitura.nomes, contains('Marco de 7 dias, conquistado'));
      expect(leitura.nomes, contains('Marco de 14 dias, bloqueado'));
    });

    testWidgets('histórico detalhado diz concluído ou não concluído', (
      tester,
    ) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaProgresso());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      // Dias ímpares são concluídos no fixture; pares, não. O item da lista
      // funde data, status e subtítulo num nó só, então a linha é procurada
      // dentro dele.
      bool temLinha(String linha) => leitura.nomes.any(
            (nome) => nome.split('\n').contains(linha),
          );
      expect(temLinha('Concluído'), isTrue);
      expect(temLinha('Não concluído'), isTrue);
    });

    testWidgets('nenhuma ação fica sem nome', (tester) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaProgresso());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.semNome, isEmpty);
    });
  });

  group('Calendário', () {
    testWidgets('dia com favorito e anotação anuncia os dois e o hoje', (
      tester,
    ) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaCalendario());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(
        leitura.nomes,
        contains(
          'Dia 6, Evangelho disponível, favoritado, com anotação, hoje',
        ),
      );
    });

    testWidgets('dia sem Evangelho publicado continua dizendo isso', (
      tester,
    ) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaCalendario());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.nomes, contains('Dia 7, Evangelho ainda não publicado'));
    });

    testWidgets('nenhuma ação fica sem nome', (tester) async {
      final semantica = tester.ensureSemantics();
      await pumpTela(tester, telaCalendario());
      final leitura = await _lerTelaRolando(tester);
      semantica.dispose();

      expect(leitura.semNome, isEmpty);
    });
  });
}

/// Nomes (rótulo ou dica) e ações sem nome vistos enquanto a tela rola inteira.
///
/// Rolar aos poucos importa: itens fora da área visível não ficam na árvore de
/// semântica, então uma leitura só do fim da tela deixaria de fora os do topo.
class _Leitura {
  final Set<String> nomes = {};
  final Set<String> semNome = {};
}

Future<_Leitura> _lerTelaRolando(WidgetTester tester) async {
  final leitura = _Leitura();
  final rolagens = find.byType(Scrollable);
  // Sem rolagem na tela, lê uma vez só.
  final passos = rolagens.evaluate().isEmpty ? 1 : 40;
  for (var i = 0; i < passos; i++) {
    _visita(tester.getSemantics(find.byType(Scaffold).first), leitura, i);
    if (passos > 1) {
      await tester.drag(rolagens.first, const Offset(0, -200));
      await tester.pumpAndSettle();
    }
  }
  return leitura;
}

void _visita(SemanticsNode no, _Leitura leitura, int passo) {
  final dados = no.getSemanticsData();
  final nome = dados.label.trim();
  final dica = dados.tooltip.trim();
  if (nome.isNotEmpty) leitura.nomes.add(nome);
  if (dica.isNotEmpty) leitura.nomes.add(dica);

  final toque = dados.hasAction(SemanticsAction.tap);
  if (toque && nome.isEmpty && dica.isEmpty && dados.value.trim().isEmpty) {
    leitura.semNome.add('nó ${no.id} (passo $passo)');
  }

  no.visitChildren((filho) {
    _visita(filho, leitura, passo);
    return true;
  });
}
