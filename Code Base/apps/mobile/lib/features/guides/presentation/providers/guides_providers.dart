import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/guides_repository.dart';

final guidesProvider = FutureProvider.autoDispose<List<Guide>>((ref) => ref.watch(guidesRepositoryProvider).list());

final guideProvider =
    FutureProvider.autoDispose.family<Guide, String>((ref, id) => ref.watch(guidesRepositoryProvider).get(id));
