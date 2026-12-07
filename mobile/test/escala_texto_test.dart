import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'support/telas_de_teste.dart';

/// Escalas de texto que o sistema pode pedir (acessibilidade "texto grande").
const _escalas = <double>[1.0, 1.5, 2.0];

void main() {
  // Garante que o detector de texto cortado funciona (senão o teste passaria
  // sempre, sem olhar nada).
  testWidgets('detector de texto cortado acusa texto que estoura maxLines', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: SizedBox(
            width: 60,
            child: Text(
              'texto longo que não cabe em uma linha só',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ),
      ),
    );
    expect(textosCortados(tester), isNotEmpty);
  });

  for (final escala in _escalas) {
    group('com texto em ${escala}x', () {
      testWidgets('card Hoje não transborda', (tester) async {
        await pumpTela(tester, telaHoje(), escala: escala);
        await rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(textosCortados(tester), isEmpty);
      });

      testWidgets('Progresso não transborda', (tester) async {
        await pumpTela(tester, telaProgresso(), escala: escala);
        await rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(textosCortados(tester), isEmpty);
      });

      testWidgets('Calendário não transborda', (tester) async {
        await pumpTela(tester, telaCalendario(), escala: escala);
        await rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(textosCortados(tester), isEmpty);
      });
    });
  }
}
