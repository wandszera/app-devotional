import 'package:flutter/material.dart';
import '../../theme/app_palette.dart';

class ProgressHistoryListItem extends StatelessWidget {
  const ProgressHistoryListItem({
    required this.date,
    required this.completed,
    super.key,
  });

  final String date;
  final bool completed;

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    // Material próprio: a cor do tile e o splash ficam visíveis mesmo
    // quando há um fundo colorido entre o ListTile e o Material da tela.
    return Material(
      type: MaterialType.transparency,
      child: ListTile(
        tileColor: context.palette.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(18),
        ),
        leading: Icon(
          completed ? Icons.check_circle : Icons.circle_outlined,
          color: colorScheme.primary,
          semanticLabel: completed ? 'Concluído' : 'Não concluído',
        ),
        title: Text(date),
        subtitle: const Text('Devocional marcado como concluído'),
      ),
    );
  }
}
