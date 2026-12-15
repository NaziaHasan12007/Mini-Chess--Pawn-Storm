import 'package:flutter/material.dart';

class MoveHistoryBar extends StatelessWidget {
  const MoveHistoryBar({super.key});

  @override
  Widget build(BuildContext context) => Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('Move history', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            const Text('Moves will appear here when GameController is connected.', style: TextStyle(color: Colors.black54)),
          ]),
        ),
      );
}
