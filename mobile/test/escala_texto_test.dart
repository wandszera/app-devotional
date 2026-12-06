import 'package:app_devocional_mobile/src/features/home/liturgical_calendar_tab.dart';
import 'package:app_devocional_mobile/src/features/home/progress_support.dart';
import 'package:app_devocional_mobile/src/features/home/progress_tab_content.dart';
import 'package:app_devocional_mobile/src/features/home/today_tab_content.dart';
import 'package:app_devocional_mobile/src/models/devotional_models.dart';
import 'package:app_devocional_mobile/src/models/gospel_models.dart';
import 'package:app_devocional_mobile/src/models/retention_models.dart';
import 'package:app_devocional_mobile/src/services/gospel_store.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';

/// Tela de celular comum (360 x 800 pt lógicos).
const _tamanhoTelefone = Size(360, 800);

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
    expect(_textosCortados(tester), isNotEmpty);
  });

  for (final escala in _escalas) {
    group('com texto em ${escala}x', () {
      testWidgets('card Hoje não transborda', (tester) async {
        await _pumpEmEscala(tester, _telaHoje(), escala);
        await _rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(_textosCortados(tester), isEmpty);
      });

      testWidgets('Progresso não transborda', (tester) async {
        await _pumpEmEscala(tester, _telaProgresso(), escala);
        await _rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(_textosCortados(tester), isEmpty);
      });

      testWidgets('Calendário não transborda', (tester) async {
        await _pumpEmEscala(tester, _telaCalendario(), escala);
        await _rolarAteOFim(tester);

        expect(tester.takeException(), isNull);
        expect(_textosCortados(tester), isEmpty);
      });
    });
  }
}

Future<void> _pumpEmEscala(
  WidgetTester tester,
  Widget tela,
  double escala,
) async {
  tester.view.physicalSize = _tamanhoTelefone;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);

  await tester.pumpWidget(
    MaterialApp(
      builder: (context, child) {
        return MediaQuery(
          data: MediaQuery.of(context).copyWith(
            textScaler: TextScaler.linear(escala),
          ),
          child: child!,
        );
      },
      home: Scaffold(body: tela),
    ),
  );
  await tester.pumpAndSettle();
}

/// Rola a tela inteira para que todos os itens sejam construídos e medidos.
Future<void> _rolarAteOFim(WidgetTester tester) async {
  final rolagem = find.byType(Scrollable).first;
  for (var i = 0; i < 12; i++) {
    await tester.drag(rolagem, const Offset(0, -400));
    await tester.pumpAndSettle();
  }
}

/// Textos que o Flutter cortou por causa de `maxLines`.
List<String> _textosCortados(WidgetTester tester) {
  return tester
      .renderObjectList<RenderParagraph>(find.byType(RichText))
      .where((p) => p.didExceedMaxLines)
      .map((p) => p.text.toPlainText())
      .toList();
}

Widget _telaHoje() {
  return TodayTabContent(
    greeting: 'Bom dia, Wanderson',
    focusMessage: 'Reserve alguns minutos para ouvir a Palavra hoje.',
    coaching: HabitCoachingMessage(
      title: 'Siga no ritmo com calma',
      body: 'Você está construindo um hábito. Um dia de cada vez, sem cobrança.',
      badgeLabel: 'Continue',
      tone: 'building',
    ),
    officialMilestone: null,
    habitStatus: HabitStatusSnapshot(
      title: 'Status do hábito',
      body: 'Quatro dias na última semana. Falta pouco para o próximo marco.',
      badgeLabel: 'Em construção',
      tone: 'building',
      currentStreak: 3,
      officialMilestone: 7,
      nextMilestone: 7,
      weekCount: 4,
    ),
    missionTitle: 'Missão do dia',
    missionBody: 'Leia o devocional de hoje e registre a sua leitura.',
    completed: false,
    devotional: DevotionalCardModel(
      id: 1,
      title: 'Pescar com Jesus, mesmo quando a noite foi longa e sem frutos',
      content: 'Conteúdo do devocional.',
      date: '2026-12-06',
      completed: false,
      isFavorited: false,
      guidance: DevotionalGuidanceModel(
        title: 'Siga no ritmo',
        body: 'Hoje ainda conta.',
        accentLabel: 'Continue',
        tone: 'building',
        currentStreak: 3,
        nextMilestone: 7,
      ),
      liturgicalTitle:
          'Terça-feira da 33ª Semana do Tempo Comum, memória de Santa Cecília',
      gospelReference: 'Lc 5,1-11',
    ),
    currentStreak: 3,
    longestStreak: 9,
    nextMilestone: 7,
    submitting: false,
    onOpenReader: () {},
    onComplete: () {},
    onShare: () {},
    onRefresh: () async {},
    onToggleFavorite: () {},
  );
}

Widget _telaProgresso() {
  return ProgressTabContent(
    insights: (
      title: 'Você está no caminho certo',
      body: 'Três dias seguidos esta semana. Continue no seu ritmo.',
      accentLabel: 'Constância',
      weekCount: 4,
      inferredStreak: 3,
      latestMilestone: 7,
    ),
    referenceDate: DateTime(2026, 12, 1),
    leadingOffset: DateTime(2026, 12, 1).weekday % 7,
    daysInMonth: 31,
    completedMap: const {
      '2026-12-1': true,
      '2026-12-2': true,
      '2026-12-3': true,
    },
    monthLabel: 'dezembro de 2026',
    isSameDay: ProgressSupport.isSameDay,
    progress: [
      for (var dia = 1; dia <= 10; dia++)
        ProgressEntry(
          date: '2026-12-${dia.toString().padLeft(2, '0')}',
          completed: dia.isOdd,
        ),
    ],
    streak: StreakModel(
      currentStreak: 3,
      longestStreak: 9,
      lastActivityDate: '2026-12-05',
      latestMilestone: 7,
    ),
    onRefresh: () async {},
  );
}

Widget _telaCalendario() {
  return LiturgicalCalendarTab(
    store: _BibliotecaFalsa(),
    month: DateTime(2026, 12),
    today: DateTime(2026, 12, 6),
  );
}

class _BibliotecaFalsa implements GospelLibraryRepository {
  @override
  Future<List<GospelCalendarEntry>> loadMonth(DateTime month) async {
    return [
      const GospelCalendarEntry(
        gospel: GospelModel(
          date: '2026-12-06',
          title: 'Evangelho com um título bem longo para caber na tela',
          reference: 'Mt 17,1-9 (Transfiguração do Senhor)',
          text: 'Texto do Evangelho de teste para o calendário litúrgico.',
        ),
        personalState: GospelPersonalState(
          isFavorite: true,
          note: 'Nota já salva',
        ),
      ),
    ];
  }

  @override
  Future<void> saveNote(String date, String note) async {}

  @override
  Future<void> setFavorite(String date, bool isFavorite) async {}
}
