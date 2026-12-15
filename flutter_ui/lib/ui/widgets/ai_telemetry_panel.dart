import 'package:flutter/material.dart';

class AiTelemetryPanel extends StatelessWidget {
  const AiTelemetryPanel({super.key});

  @override
  Widget build(BuildContext context) => Card(
        child: ExpansionTile(
          title: const Text('AI telemetry'),
          subtitle: const Text('Waiting for a search result'),
          childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
          children: const [
            _Metric(label: 'Depth', value: '—'),
            _Metric(label: 'Nodes', value: '—'),
            _Metric(label: 'Score', value: '—'),
            _Metric(label: 'Elapsed', value: '—'),
            SizedBox(height: 8),
            Align(alignment: Alignment.centerLeft, child: Text('Principal variation will be supplied by SearchStats.', style: TextStyle(color: Colors.black54))),
          ],
        ),
      );
}

class _Metric extends StatelessWidget {
  const _Metric({required this.label, required this.value});
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [Text(label), Text(value, style: const TextStyle(fontWeight: FontWeight.w700))]),
      );
}
