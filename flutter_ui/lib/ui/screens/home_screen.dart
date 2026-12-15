import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import 'game_screen.dart';
import 'settings_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: const Text('MINI CHESS', style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 1.5)),
          actions: [
            IconButton(
              tooltip: 'Settings',
              onPressed: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => const SettingsScreen())),
              icon: const Icon(Icons.tune_rounded),
            ),
            const SizedBox(width: 8),
          ],
        ),
        body: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Container(
                    height: 210,
                    decoration: BoxDecoration(color: AppTheme.green, borderRadius: BorderRadius.circular(28)),
                    child: const Center(child: Text('♜  ♞  ♝  ♛  ♚', style: TextStyle(fontSize: 42, color: Colors.white))),
                  ),
                  const SizedBox(height: 28),
                  Text('A smaller board.\nA sharper game.', style: Theme.of(context).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w800, color: AppTheme.ink)),
                  const SizedBox(height: 10),
                  Text('Play Mini Chess locally and explore the AI’s thinking.', style: Theme.of(context).textTheme.bodyLarge?.copyWith(color: Colors.black54)),
                  const SizedBox(height: 28),
                  FilledButton.icon(
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => const GameScreen())),
                    icon: const Icon(Icons.play_arrow_rounded),
                    label: const Text('New game'),
                    style: FilledButton.styleFrom(padding: const EdgeInsets.symmetric(vertical: 17)),
                  ),
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => const GameScreen(aiVsAi: true))),
                    icon: const Icon(Icons.smart_toy_outlined),
                    label: const Text('AI vs AI demo'),
                    style: OutlinedButton.styleFrom(padding: const EdgeInsets.symmetric(vertical: 16)),
                  ),
                  const SizedBox(height: 12),
                  const Text('UI scaffold · Shared rules and AI connect through GameController', textAlign: TextAlign.center, style: TextStyle(color: Colors.black45, fontSize: 12)),
                ],
              ),
            ),
          ),
        ),
      );
}
