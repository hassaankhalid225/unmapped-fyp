import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'app.dart';
import 'core/dummy/dummy_data.dart';
import 'core/storage/local_cache.dart';
import 'core/theme/app_colors.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: AppColors.transparent,
      statusBarIconBrightness: Brightness.dark,
    ),
  );
  await LocalCache.init();
  final dummyData = await DummyData.load();
  runApp(ProviderScope(overrides: [dummyDataProvider.overrideWithValue(dummyData)], child: const UnmappedApp()));
}
