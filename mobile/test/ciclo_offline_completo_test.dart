import 'dart:convert';
import 'dart:io';

import 'package:app_devocional_mobile/src/services/api_client.dart';
import 'package:app_devocional_mobile/src/services/auth_store.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

// Ciclo offline completo (F03): concluir sem rede grava a data local de hoje na
// fila, e a sincronização envia essa mesma data. Usa só a API pública do
// ApiClient e MockClient; nada de sqflite nem de Firebase.

const _fila = 'pending_completions_anonymous';

// Mesma regra de data de ApiClient._localDateString(): a data local do aparelho.
String _hojeLocal() => DateTime.now().toIso8601String().split('T').first;

ApiClient _api(MockClient mock) =>
    ApiClient(authStore: AuthStore(), baseUrl: 'http://test', client: mock);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('ciclo offline de conclusão', () {
    test('concluir sem rede devolve o resultado offline e grava a data local '
        'de hoje na fila', () async {
      SharedPreferences.setMockInitialValues({});
      final api = _api(MockClient((_) async {
        throw const SocketException('sem rede');
      }));

      final resultado = await api.completeTodayDevotional();

      expect(resultado.devotionalId, 0);
      expect(resultado.feedback.title, 'Offline, mas garantido!');
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), [_hojeLocal()]);
    });

    test('com a rede de volta, a sincronização envia a mesma data gravada '
        'offline e esvazia a fila', () async {
      SharedPreferences.setMockInitialValues({});
      var redeDisponivel = false;
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        if (!redeDisponivel) {
          throw const SocketException('sem rede');
        }
        expect(request.url.path, '/devotional/complete');
        envios.add(request.url.queryParameters['completed_date']);
        return _json({}, 200);
      }));

      await api.completeTodayDevotional();
      expect(envios, isEmpty, reason: 'sem rede, nada é enviado na hora');

      redeDisponivel = true;
      await api.syncPendingCompletions();

      expect(envios, [_hojeLocal()]);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });

    test('duas conclusões offline no mesmo dia gravam uma só data e enviam '
        'uma só vez', () async {
      SharedPreferences.setMockInitialValues({});
      var redeDisponivel = false;
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        if (!redeDisponivel) {
          throw const SocketException('sem rede');
        }
        envios.add(request.url.queryParameters['completed_date']);
        return _json({}, 200);
      }));

      await api.completeTodayDevotional();
      await api.completeTodayDevotional();

      var prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), [_hojeLocal()]);

      redeDisponivel = true;
      await api.syncPendingCompletions();

      expect(envios, [_hojeLocal()]);
      prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });
  });
}

http.Response _json(Object corpo, [int status = 200]) =>
    http.Response(jsonEncode(corpo), status);
