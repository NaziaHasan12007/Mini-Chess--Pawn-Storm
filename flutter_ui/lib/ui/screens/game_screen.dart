import 'package:flutter/material.dart';

import '../widgets/ai_telemetry_panel.dart';
import '../widgets/mini_chess_board.dart';
import '../widgets/move_history_bar.dart';

class GameScreen extends StatelessWidget {
  const GameScreen({super.key, this.aiVsAi = false});

  final bool aiVsAi;

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: Text(aiVsAi ? 'AI demonstration' : 'Local game'),
          actions: [IconButton(tooltip: 'Reset game', onPressed: () {}, icon: const Icon(Icons.restart_alt_rounded))],
        ),
        body: SafeArea(
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 900),
              child: LayoutBuilder(builder: (context, constraints) {
                final wide = constraints.maxWidth >= 680;
                final board = const MiniChessBoard();
                final sidePanel = const Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [MoveHistoryBar(), SizedBox(height: 12), AiTelemetryPanel()],
                );
                return SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: wide
                      ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [Expanded(flex: 6, child: board), const SizedBox(width: 20), Expanded(flex: 4, child: sidePanel)])
                      : Column(children: [board, const SizedBox(height: 16), sidePanel]),
                );
              }),
            ),
          ),
        ),
      );
}
