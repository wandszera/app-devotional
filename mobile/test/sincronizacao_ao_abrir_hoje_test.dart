import 'dart:convert';
import 'dart:io';

import 'package:app_devocional_mobile/src/services/api_client.dart';
import 'package:app_devocional_mobile/src/services/auth_store.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

// F04: o gatilho da fila offline. Ao abrir o Hoje com rede, getTodayDevotional
// dispara syncPendingCompletions sem await. Usa só a API pública do ApiClient
// e SharedPreferences mockado; nada de sqflite nem de Firebase.

const _fila = 'pending_completions_anonymous';

ApiClient _api(MockClient mock) =>
    ApiClient(authStore: AuthStore(), baseUrl: 'http://test', client: mock);

http.Response _json(Object corpo, [int status = 200]) =>
    http.Response(jsonEncode(corpo), status);

Map<String, Object?> _devocionalHoje(String data) {
  return {
    'devotional': {
      'id': 1,
      'title': 'Título de teste',
      'content': 'Conteúdo de teste.',
      'date': data,
      'liturgical_title': '',
      'gospel_reference': '',
      'source_url': '',
    },
    'completed': false,
    'is_favorited': false,
    'guidance': {'title': 'Siga no ritmo', 'body': 'Hoje conta.'},
  };
}

/// Espera (sem sleep fixo) até [condicao] valer para a fila salva, com teto de
/// ~1 s. A sincronização roda em segundo plano, então o teste observa o efeito.
Future<void> _esperarFila(
  bool Function(List<String>? fila) condicao, {
  String descricao = 'condição da fila',
}) async {
  final limite = DateTime.now().add(const Duration(seconds: 1));
  while (true) {
    final prefs = await SharedPreferences.getInstance();
    if (condicao(prefs.getStringList(_fila))) {
      return;
    }
    if (DateTime.now().isAfter(limite)) {
      fail('$descricao não aconteceu em 1 s');
    }
    await Future<void>.delayed(const Duration(milliseconds: 10));
  }
}

Future<void> _esperarEnvio(List<String?> envios, String data) async {
  final limite = DateTime.now().add(const Duration(seconds: 1));
  while (!envios.contains(data)) {
    if (DateTime.now().isAfter(limite)) {
      fail('envio de $data não foi tentado em 1 s');
    }
    await Future<void>.delayed(const Duration(milliseconds: 10));
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('abrir o Hoje sincroniza a fila de conclusões', () {
    test('com rede, Hoje devolve o card e envia a data pendente em seguida',
        () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-11'],
      });
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        if (request.url.path == '/devotional/today') {
          return _json(_devocionalHoje('2026-12-12'));
        }
        if (request.url.path == '/devotional/complete') {
          envios.add(request.url.queryParameters['completed_date']);
          return _json({}, 200);
        }
        return http.Response('não encontrado', 404);
      }));

      final card = await api.getTodayDevotional();

      expect(card.date, '2026-12-12');
      await _esperarFila(
        (fila) => fila == null,
        descricao: 'esvaziar a fila',
      );
      expect(envios, ['2026-12-11']);
    });

    test('se o envio falha com 503, Hoje continua mostrando o card e a data '
        'segue na fila', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-11'],
      });
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        if (request.url.path == '/devotional/today') {
          return _json(_devocionalHoje('2026-12-12'));
        }
        if (request.url.path == '/devotional/complete') {
          envios.add(request.url.queryParameters['completed_date']);
          return http.Response('indisponível', 503);
        }
        return http.Response('não encontrado', 404);
      }));

      final card = await api.getTodayDevotional();

      expect(card.date, '2026-12-12');
      // O envio foi disparado pelo Hoje e falhou; a fila não pode perder a data.
      await _esperarEnvio(envios, '2026-12-11');
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-11']);
    });

    test('sem rede, Hoje não tenta enviar a fila (o cache local não é '
        'exercitado aqui: o sqflite não sobe em teste)', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-11'],
      });
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        if (request.url.path == '/devotional/today') {
          throw const SocketException('sem rede');
        }
        if (request.url.path == '/devotional/complete') {
          envios.add(request.url.queryParameters['completed_date']);
          return _json({}, 200);
        }
        return http.Response('não encontrado', 404);
      }));

      // Sem cache nem catálogo para hoje, Hoje pode falhar com ApiException;
      // o que importa aqui é que a fila não é enviada. Se houver card de
      // contingência, também está correto.
      try {
        await api.getTodayDevotional();
      } on ApiException {
        // esperado quando não há cache para a data real de hoje
      }

      // Deixa a fila de microtarefas girar: se houvesse gatilho, o envio sairia aqui.
      for (var i = 0; i < 20; i++) {
        await Future<void>.delayed(Duration.zero);
      }
      expect(envios, isEmpty);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-11']);
    });
  });
}
