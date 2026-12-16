import 'dart:convert';

import 'package:app_devocional_mobile/src/services/api_client.dart';
import 'package:app_devocional_mobile/src/services/auth_store.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

// Caracterização (F08): o app manda cada data pendente com `completed_date`,
// da mais antiga para a mais nova (a fila ordena as datas), e para no primeiro
// erro que não é permanente. Um 422 ("data futura") vem quando a data enviada é
// posterior ao dia do servidor, o que acontece quando o aparelho está adiantado
// em relação ao fuso da conta. Estes testes descrevem o comportamento atual e
// não mudam api_client.dart; a correção do fuso fica para a F09.

const _fila = 'pending_completions_anonymous';

ApiClient _api(MockClient mock) =>
    ApiClient(authStore: AuthStore(), baseUrl: 'http://test', client: mock);

http.Response _dataFutura() => http.Response(
      jsonEncode({'detail': 'completed_date cannot be in the future'}),
      422,
    );

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('divergência de dia entre app e servidor', () {
    test(
        'aparelho em D+1 e servidor ainda em D: D é aceita e sai da fila; D+1 '
        'leva 422, fica na fila e só vai quando o servidor alcança o dia',
        () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-16', '2026-12-15'],
      });
      final envios = <String?>[];
      var servidorAlcancouODia = false;
      final api = _api(MockClient((request) async {
        final data = request.url.queryParameters['completed_date'];
        envios.add(data);
        if (data == '2026-12-16' && !servidorAlcancouODia) {
          return _dataFutura();
        }
        return http.Response('{}', 200);
      }));

      await api.syncPendingCompletions();

      // A fila ordena as datas: D (15) vai antes de D+1 (16), mesmo tendo
      // sido gravada depois na lista de preferências.
      expect(envios, ['2026-12-15', '2026-12-16']);
      var prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-16']);

      servidorAlcancouODia = true;
      envios.clear();
      await api.syncPendingCompletions();

      expect(envios, ['2026-12-16']);
      prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), isNull);
    });

    test(
        '422 na data mais antiga para a fila: o envio para ali e as datas '
        'seguintes nem são tentadas, e nenhuma se perde', () async {
      SharedPreferences.setMockInitialValues({
        _fila: ['2026-12-15', '2026-12-16'],
      });
      final envios = <String?>[];
      final api = _api(MockClient((request) async {
        envios.add(request.url.queryParameters['completed_date']);
        return _dataFutura();
      }));

      await api.syncPendingCompletions();

      // Se o servidor recusa D por ser futura, também recusaria D+1, que é
      // posterior. Por isso parar aqui não atrasa um envio que daria certo.
      expect(envios, ['2026-12-15']);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList(_fila), ['2026-12-15', '2026-12-16']);
    });
  });
}
