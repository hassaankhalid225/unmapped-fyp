import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../constants/app_strings.dart';
import '../network/api_exception.dart';
import '../theme/app_spacing.dart';
import 'skeleton.dart';

/// Readable message for anything a provider threw.
String errorMessage(Object error) => error is ApiException ? error.message : AppStrings.somethingWrong;

class ErrorView extends StatelessWidget {
  const ErrorView({super.key, required this.message, this.onRetry});
  final String message;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) => Center(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.xl),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.cloud_off_rounded, size: 48, color: Theme.of(context).colorScheme.primary),
              AppSpacing.gapMd,
              Text(message, textAlign: TextAlign.center),
              if (onRetry != null) ...[
                AppSpacing.gapMd,
                OutlinedButton(onPressed: onRetry, child: const Text(AppStrings.retry)),
              ],
            ],
          ),
        ),
      );
}

class EmptyView extends StatelessWidget {
  const EmptyView({super.key, required this.message, this.icon = Icons.explore_outlined, this.action});
  final String message;
  final IconData icon;
  final Widget? action;

  @override
  Widget build(BuildContext context) => Center(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.xl),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(icon, size: 56, color: Theme.of(context).colorScheme.primary),
              AppSpacing.gapMd,
              Text(message, textAlign: TextAlign.center, style: Theme.of(context).textTheme.titleMedium),
              if (action != null) ...[AppSpacing.gapLg, action!],
            ],
          ),
        ),
      );
}

/// Shimmering placeholder rows while the first response is on its way.
class LoadingView extends StatelessWidget {
  const LoadingView({super.key, this.rows = 4, this.rowHeight = 72});
  final int rows;
  final double rowHeight;

  @override
  Widget build(BuildContext context) => ListView.separated(
        padding: const EdgeInsets.all(AppSpacing.lg),
        shrinkWrap: true,
        physics: const NeverScrollableScrollPhysics(),
        itemCount: rows,
        separatorBuilder: (_, __) => AppSpacing.gapSm,
        itemBuilder: (_, __) => ClipRRect(borderRadius: AppRadius.card, child: Skeleton(height: rowHeight)),
      );
}

/// Loading → skeleton, error → [ErrorView] with retry, data → [data].
/// Keeps showing the previous data while a refresh is running.
class AsyncValueView<T> extends StatelessWidget {
  const AsyncValueView({super.key, required this.value, required this.data, this.onRetry, this.loading});
  final AsyncValue<T> value;
  final Widget Function(T data) data;
  final VoidCallback? onRetry;
  final Widget? loading;

  @override
  Widget build(BuildContext context) => value.when(
        data: data,
        loading: () => loading ?? const LoadingView(),
        error: (e, _) => ErrorView(message: errorMessage(e), onRetry: onRetry),
      );
}
