import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:app_devocional_mobile/src/theme/app_palette.dart';

// Contraste de texto (WCAG 2.1, critério 1.4.3: mínimo 4,5:1 para texto normal).
// Registro completo e pares que ainda falham: docs/acessibilidade-contraste.md.
//
// Só os pares de texto que passam hoje são verificados. Os que falham
// (dourado sobre cartão no claro, título litúrgico sobre o gradiente do hero,
// goldLight escuro como texto) dependem de decisão de cor do Wanderson e não
// estão afirmados aqui, para não travar o CI antes da decisão.

const _minimoTexto = 4.5;

double _contraste(Color a, Color b) {
  final la = a.computeLuminance();
  final lb = b.computeLuminance();
  final claro = la > lb ? la : lb;
  final escuro = la > lb ? lb : la;
  return (claro + 0.05) / (escuro + 0.05);
}

List<(String, Color, Color)> _paresDeTexto(AppPalette p) => [
      ('texto principal sobre fundo', p.ink, p.bg),
      ('texto principal sobre cartão', p.ink, p.surface),
      ('texto principal sobre superfície suave', p.ink, p.surfaceSoft),
      ('texto secundário sobre fundo', p.muted, p.bg),
      ('texto secundário sobre cartão', p.muted, p.surface),
      ('texto secundário sobre superfície suave', p.muted, p.surfaceSoft),
      ('verde sobre cartão', p.primary, p.surface),
      ('verde sobre fundo', p.primary, p.bg),
      ('texto sobre botão verde', p.onPrimary, p.primary),
      ('texto escuro sobre pílula verde', p.primaryDeep, p.primarySoft),
      ('texto sobre pílula verde clara', p.ink, p.primarySoft),
      ('texto sobre pílula dourada', p.ink, p.goldSoft),
      ('texto de sucesso sobre fundo de sucesso', p.success, p.successSoft),
      ('texto de erro sobre fundo de erro', p.wine, p.wineSoft),
      ('texto de erro sobre cartão', p.wine, p.surface),
    ];

void main() {
  group('contraste de texto (mínimo 4,5:1)', () {
    test('tema claro: pares de texto que passam continuam passando', () {
      for (final (nome, texto, fundo) in _paresDeTexto(AppPalette.light)) {
        expect(
          _contraste(texto, fundo),
          greaterThanOrEqualTo(_minimoTexto),
          reason: 'claro: $nome',
        );
      }
    });

    test('tema escuro (proposta): pares de texto que passam continuam passando', () {
      for (final (nome, texto, fundo) in _paresDeTexto(AppPalette.dark)) {
        expect(
          _contraste(texto, fundo),
          greaterThanOrEqualTo(_minimoTexto),
          reason: 'escuro: $nome',
        );
      }
    });
  });
}
