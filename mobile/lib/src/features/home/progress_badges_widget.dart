import 'package:flutter/material.dart';

import '../../models/devotional_models.dart';
import 'home_layout_widgets.dart';
import '../../theme/app_palette.dart';

class ProgressBadgesWidget extends StatelessWidget {
  const ProgressBadgesWidget({
    required this.streak,
    super.key,
  });

  final StreakModel streak;

  static const List<int> _milestones = [3, 7, 14, 30, 60, 100];

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const HomeSectionTitle(title: 'Meus Emblemas'),
        const HomeGap12(),
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: colorScheme.surface,
            borderRadius: BorderRadius.circular(24),
            border: Border.all(color: colorScheme.outlineVariant),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withValues(alpha: 0.03),
                blurRadius: 10,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: LayoutBuilder(
            builder: (context, restricoes) {
              // 3 emblemas por linha, com 20 pt entre eles. A altura de cada
              // emblema segue o conteúdo, então o texto ampliado não estoura.
              final largura = (restricoes.maxWidth - 40) / 3;
              return Wrap(
                spacing: 20,
                runSpacing: 20,
                children: [
                  for (final milestone in _milestones)
                    SizedBox(
                      width: largura,
                      child: _BadgeItem(
                        milestone: milestone,
                        isUnlocked: streak.longestStreak >= milestone,
                      ),
                    ),
                ],
              );
            },
          ),
        ),
      ],
    );
  }
}

class _BadgeItem extends StatelessWidget {
  const _BadgeItem({
    required this.milestone,
    required this.isUnlocked,
  });

  final int milestone;
  final bool isUnlocked;

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;

    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        AnimatedContainer(
          duration: const Duration(milliseconds: 300),
          height: 60,
          width: 60,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            gradient: isUnlocked
                ? LinearGradient(
                    colors: [
                      colorScheme.secondary,
                      colorScheme.secondary.withValues(alpha: 0.7),
                    ],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  )
                : null,
            color: isUnlocked ? null : context.palette.surfaceSoft,
            boxShadow: isUnlocked
                ? [
                    BoxShadow(
                      color: colorScheme.secondary.withValues(alpha: 0.4),
                      blurRadius: 8,
                      offset: const Offset(0, 4),
                    )
                  ]
                : [],
          ),
          child: Center(
            // O estado (conquistado ou bloqueado) era só o ícone. O nó próprio
            // (container) impede que o rótulo se misture com o texto ao lado.
            child: Semantics(
              container: true,
              excludeSemantics: true,
              label: 'Marco de $milestone dias, '
                  '${isUnlocked ? 'conquistado' : 'bloqueado'}',
              child: Icon(
                isUnlocked ? Icons.emoji_events_rounded : Icons.lock_rounded,
                color: isUnlocked ? context.palette.onPrimary : context.palette.borderStrong,
                size: 32,
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
        Text(
          '$milestone dias',
          style: Theme.of(context).textTheme.labelMedium?.copyWith(
                fontWeight: isUnlocked ? FontWeight.bold : FontWeight.normal,
                color: isUnlocked ? colorScheme.primary : context.palette.muted,
              ),
        ),
      ],
    );
  }
}
