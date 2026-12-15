import 'package:flutter/material.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  bool animations = true;
  String difficulty = 'Club';

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Settings')),
        body: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Card(child: SwitchListTile(title: const Text('Animations'), subtitle: const Text('Use subtle board transitions'), value: animations, onChanged: (value) => setState(() => animations = value))),
            Card(child: ListTile(title: const Text('AI difficulty'), subtitle: const Text('Search strength for local games'), trailing: DropdownButton<String>(value: difficulty, items: const ['Casual', 'Club', 'Expert'].map((value) => DropdownMenuItem(value: value, child: Text(value))).toList(), onChanged: (value) { if (value != null) setState(() => difficulty = value); }))),
            const Card(child: ListTile(title: Text('About Mini Chess'), subtitle: Text('A compact chess variant with a shared rules and AI core.'))),
          ],
        ),
      );
}
