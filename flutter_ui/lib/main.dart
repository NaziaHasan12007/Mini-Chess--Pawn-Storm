import 'package:flutter/material.dart';

import 'ui/screens/home_screen.dart';
import 'ui/theme/app_theme.dart';

void main() => runApp(const MiniChessApp());

class MiniChessApp extends StatelessWidget {
  const MiniChessApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Mini Chess',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light,
        home: const HomeScreen(),
      );
}
