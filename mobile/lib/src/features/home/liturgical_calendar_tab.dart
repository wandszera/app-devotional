import 'package:flutter/material.dart';

import '../../models/gospel_models.dart';
import '../../services/api_client.dart';
import '../../services/gospel_store.dart';
import 'gospel_reader_page.dart';
import 'home_layout_widgets.dart';
import 'home_state_widgets.dart';

class LiturgicalCalendarTab extends StatefulWidget {
  const LiturgicalCalendarTab({
    this.apiClient,
    this.store,
    this.month,
    this.today,
    super.key,
  });

  final ApiClient? apiClient;
  final GospelLibraryRepository? store;
  final DateTime? month;
  final DateTime? today;

  @override
  State<LiturgicalCalendarTab> createState() => _LiturgicalCalendarTabState();
}

class _LiturgicalCalendarTabState extends State<LiturgicalCalendarTab> {
  late final GospelLibraryRepository _store = widget.store ??
      GospelLibraryStore(
        catalogSource: widget.apiClient == null
            ? null
            : ApiGospelCatalogSource(apiClient: widget.apiClient!),
      );
  List<GospelCalendarEntry> _entries = const [];
  bool _loading = true;
  String? _errorMessage;

  DateTime get _month => widget.month ?? DateTime(2026, 9);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _errorMessage = null;
    });
    try {
      final entries = await _store.loadMonth(_month);
      if (!mounted) {
        return;
      }
      setState(() {
        _entries = entries;
        _loading = false;
      });
    } catch (_) {
      if (!mounted) {
        return;
      }
      setState(() {
        _loading = false;
        _errorMessage = 'Não foi possível abrir o calendário litúrgico.';
      });
    }
  }

  Future<void> _openGospel(GospelCalendarEntry entry) async {
    await Navigator.of(context).push<void>(
      MaterialPageRoute(
        builder: (_) => GospelReaderPage(
          initialDate: DateTime.parse(entry.gospel.date),
          store: _store,
        ),
      ),
    );
    await _load();
  }

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    if (_loading) {
      return const HomeLoadingView();
    }
    if (_errorMessage != null) {
      return HomeErrorView(message: _errorMessage!);
    }

    final entriesByDate = {for (final entry in _entries) entry.gospel.date: entry};
    final daysInMonth = DateUtils.getDaysInMonth(_month.year, _month.month);
    final leadingDays = DateTime(_month.year, _month.month).weekday % 7;
    final today = widget.today ?? DateTime.now();
    final isCurrentMonth = today.year == _month.year && today.month == _month.month;

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            'Calendário litúrgico',
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                  color: colorScheme.onSurface,
                ),
          ),
          const SizedBox(height: 4),
          Text(
            'Setembro de 2026',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  color: colorScheme.primary,
                ),
          ),
          const SizedBox(height: 8),
          Text(
            'Toque em uma data publicada para abrir o Evangelho. Coração e anotação indicam dados privados deste dispositivo.',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: colorScheme.onSurfaceVariant,
                ),
          ),
          const SizedBox(height: 20),
          if (_entries.isEmpty) ...[
            const HomeEmptyCard(
              message: 'Nenhum Evangelho foi publicado para este mês ainda.',
            ),
            const SizedBox(height: 20),
          ],
          _WeekdayHeader(),
          const SizedBox(height: 8),
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 7,
              mainAxisSpacing: 6,
              crossAxisSpacing: 6,
              childAspectRatio: 0.88 / fatorDeTextoDoSistema(context),
            ),
            itemCount: leadingDays + daysInMonth,
            itemBuilder: (context, index) {
              if (index < leadingDays) {
                return const SizedBox.shrink();
              }
              final day = index - leadingDays + 1;
              final date = DateTime(_month.year, _month.month, day);
              final entry = entriesByDate[_dateKey(date)];
              final isToday = isCurrentMonth && today.day == day;
              return _CalendarDay(
                key: Key('calendar-day-${_dateKey(date)}'),
                day: day,
                entry: entry,
                isToday: isToday,
                onTap: entry == null ? null : () => _openGospel(entry),
              );
            },
          ),
          const SizedBox(height: 20),
          if (_entries.isNotEmpty)
            Text(
              '${_entries.length} Evangelho${_entries.length == 1 ? '' : 's'} publicado${_entries.length == 1 ? '' : 's'} neste mês.',
              style: Theme.of(context).textTheme.bodySmall,
            ),
        ],
      ),
    );
  }

  String _dateKey(DateTime date) {
    return '${date.year.toString().padLeft(4, '0')}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}';
  }
}

class _WeekdayHeader extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    const weekdays = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'];
    return Row(
      children: weekdays
          .map(
            (weekday) => Expanded(
              child: Center(
                child: Text(
                  weekday,
                  style: Theme.of(context).textTheme.labelSmall?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                ),
              ),
            ),
          )
          .toList(),
    );
  }
}

class _CalendarDay extends StatelessWidget {
  const _CalendarDay({
    required this.day,
    required this.entry,
    required this.isToday,
    required this.onTap,
    super.key,
  });

  final int day;
  final GospelCalendarEntry? entry;
  final bool isToday;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    final hasGospel = entry != null;
    final personal = entry?.personalState;
    return Semantics(
      button: hasGospel,
      // Os ícones de favorito, anotação e o destaque de hoje também entram no
      // rótulo: antes só o leitor de tela não os anunciava.
      label: [
        hasGospel
            ? 'Dia $day, Evangelho disponível'
            : 'Dia $day, Evangelho ainda não publicado',
        if (personal?.isFavorite ?? false) 'favoritado',
        if (personal?.hasNote ?? false) 'com anotação',
        if (isToday) 'hoje',
      ].join(', '),
      child: Material(
        color: hasGospel ? Colors.white : colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(12),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(12),
          child: Container(
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: isToday ? colorScheme.secondary : colorScheme.outlineVariant,
                width: isToday ? 2 : 1,
              ),
            ),
            padding: const EdgeInsets.all(6),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // O número já está no rótulo da célula: fica fora da leitura
                // para não ser anunciado duas vezes.
                ExcludeSemantics(
                  child: Text(
                    '$day',
                    // Número do dia numa linha só: nunca quebra dentro da célula.
                    softWrap: false,
                    style: Theme.of(context).textTheme.labelLarge?.copyWith(
                          fontWeight: isToday ? FontWeight.w800 : FontWeight.w600,
                        ),
                  ),
                ),
                const Spacer(),
                if (hasGospel)
                  // Ícones numa linha só: se não couberem na célula, encolhem
                  // em vez de empilhar e estourar a altura da grade.
                  FittedBox(
                    fit: BoxFit.scaleDown,
                    alignment: Alignment.centerLeft,
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(Icons.menu_book, size: 14),
                        if (personal!.isFavorite) ...[
                          const SizedBox(width: 2),
                          const Icon(Icons.favorite, size: 12, color: Colors.redAccent),
                        ],
                        if (personal.hasNote) ...[
                          const SizedBox(width: 2),
                          const Icon(Icons.sticky_note_2, size: 12),
                        ],
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

