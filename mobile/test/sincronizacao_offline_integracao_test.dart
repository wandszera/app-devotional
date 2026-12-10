import 'dart:convert';
import 'dart:io';

import 'package:app_devocional_mobile/src/services/api_client.dart';
import 'package:app_devocional_mobile/src/services/auth_store.dart';
import 'package:app_devocional_mobile/src/services/bundled_gospel_catalogue.dart';
import 'package:app_devocional_mobile/src/services/gospel_store.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

// Testes de integração offline (F01). Usam só a API pública do ApiClient e as
// fontes de catálogo; nada de sqflite nem de Firebase.

const _fila = 'pending_completions_anonymous';

ApiClient _api(MockClient mock) =>
    ApiClient(authStore: AuthStore(), baseUrl: 'http://test', client: mock);

http.Response _json(Object corpo, [int status = 200]) =>
    http.Response(jsonEncode(corpo), status);

Map<String, Object?> _devocionalHoje({
  required String data,
  String gospelReference = '',
  String liturgicalTitle = '',
}) {
  return {
    'devotional': {
      'id': 1,
      'title': 'Título de teste',
      'content': 'Conteúdo de teste.',
      'date': data,
      'liturgical_title': liturgicalTitle,
      'gospel_reference': gospelReference,
      'source_url': '',
    },
    'completed': false,
    'is_favorited': false,
    'guidance': {'title': 'Siga no ritmo', 'body': 'Hoje conta.'},
  };
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('fila de conclusões feitas offline', () {
    test(
        'leitura feita perto da virada é enviada com a data em que foi lida, '
        'mesmo que a sincronização rode no dia seguinte', () async {
      // Lida às 23h58 de 9/12 sem rede. A sincronização roda já em 10/12.
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-09'],
      });
      final datas = <String?>[];
      final api = _api(MockClient((request) async {
        expect(request.url.path, '/devotional/complete');
        datas.add(request.url.queryParameters['completed_date']);
        return _json({}, 200);
      }));

      await api.syncPendingCompletions();

      expect(datas, ['2026-12-09']);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });

    test('leituras de dois dias seguidos sem rede viram dois envios, cada um '
        'com a sua data', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-10', '2026-12-09'],
      });
      final datas = <String?>[];
      final api = _api(MockClient((request) async {
        datas.add(request.url.queryParameters['completed_date']);
        return _json({}, 200);
      }));

      await api.syncPendingCompletions();

      expect(datas, ['2026-12-09', '2026-12-10']);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });

    test('vários dias sem rede: para no primeiro erro de servidor e retoma '
        'na sincronização seguinte', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-06', '2026-12-07', '2026-12-08', '2026-12-09'],
      });
      final envios = <String?>[];
      var servidorFalha = true;
      final api = _api(MockClient((request) async {
        final data = request.url.queryParameters['completed_date'];
        envios.add(data);
        if (servidorFalha && data == '2026-12-08') {
          return http.Response('indisponível', 503);
        }
        return _json({}, 200);
      }));

      await api.syncPendingCompletions();

      expect(envios, ['2026-12-06', '2026-12-07', '2026-12-08']);
      var prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-08', '2026-12-09']);

      servidorFalha = false;
      envios.clear();
      await api.syncPendingCompletions();

      expect(envios, ['2026-12-08', '2026-12-09']);
      prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });

    test('sessão expirada (401) mantém todas as datas para depois', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-08', '2026-12-09'],
      });
      var chamadas = 0;
      final api = _api(MockClient((request) async {
        chamadas++;
        return http.Response('{"detail":"token expirado"}', 401);
      }));

      await api.syncPendingCompletions();

      expect(chamadas, 1);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-08', '2026-12-09']);
    });

    test('erro permanente (400) descarta só aquela data e segue com as demais',
        () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-07', '2026-12-08', '2026-12-09'],
      });
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        final data = request.url.queryParameters['completed_date'];
        envios.add(data);
        if (data == '2026-12-08') {
          return http.Response('{"detail":"data inválida"}', 400);
        }
        return _json({}, 200);
      }));

      await api.syncPendingCompletions();

      expect(envios, ['2026-12-07', '2026-12-08', '2026-12-09']);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });
  });

  group('Hoje e Calendário leem o mesmo Evangelho', () {
    test(
        'sem Evangelho na resposta de Hoje e com o calendário da API fora do '
        'ar, os dois mostram a mesma referência em todo o mês de setembro',
        () async {
      SharedPreferences.setMockInitialValues({});
      var dataDeHoje = '2026-09-01';
      final api = _api(MockClient((request) async {
        if (request.url.path == '/devotional/today') {
          return _json(_devocionalHoje(data: dataDeHoje));
        }
        if (request.url.path == '/devotional/calendar') {
          throw const SocketException('sem rede');
        }
        return http.Response('não encontrado', 404);
      }));

      // Calendário: API indisponível, então usa o catálogo empacotado.
      final calendario = await ApiGospelCatalogSource(apiClient: api).load();
      expect(calendario.version, '1');
      final porData = {for (final item in calendario.items) item.date: item};
      expect(porData, hasLength(30));

      for (var dia = 1; dia <= 30; dia++) {
        final data = '2026-09-${dia.toString().padLeft(2, '0')}';
        dataDeHoje = data;

        final card = await api.getTodayDevotional();
        final entrada = porData[data];

        expect(card.date, data, reason: 'Hoje deve ser o mesmo dia');
        expect(entrada, isNotNull, reason: 'calendário sem $data');
        expect(card.gospelReference, entrada!.reference, reason: data);
        expect(card.liturgicalTitle, entrada.title, reason: data);
        expect(card.sourceUrl, entrada.sourceUrl, reason: data);
      }

      // Ponto de referência do catálogo verificado (ver bundled_gospel_catalogue_test).
      final bundled = await BundledGospelCatalogue.instance.findByDate('2026-09-03');
      expect(bundled?.gospelReference, 'Lc 5,1-11');
    });

    test('com o calendário publicado pela API, Hoje e Calendário usam a mesma '
        'fonte para o mesmo dia', () async {
      SharedPreferences.setMockInitialValues({});
      final api = _api(MockClient((request) async {
        if (request.url.path == '/devotional/today') {
          return _json(_devocionalHoje(
            data: '2026-09-03',
            gospelReference: 'Lc 5,1-11',
            liturgicalTitle: 'Título publicado',
          ));
        }
        if (request.url.path == '/devotional/calendar') {
          return _json({
            'devotionals': [
              {
                'id': 1,
                'title': 'Título do calendário',
                'content': 'Texto publicado.',
                'date': '2026-09-03',
                'liturgical_title': 'Título publicado',
                'gospel_reference': 'Lc 5,1-11',
                'source_url': 'https://liturgiadiaria.edicoescnbb.com.br',
              },
            ],
          });
        }
        return http.Response('não encontrado', 404);
      }));

      final card = await api.getTodayDevotional();
      final calendario = await ApiGospelCatalogSource(apiClient: api).load();

      expect(calendario.version, 'api');
      final entrada =
          calendario.items.singleWhere((item) => item.date == '2026-09-03');
      expect(card.date, entrada.date);
      expect(card.gospelReference, entrada.reference);
      expect(card.liturgicalTitle, entrada.title);
    });
  });
}
