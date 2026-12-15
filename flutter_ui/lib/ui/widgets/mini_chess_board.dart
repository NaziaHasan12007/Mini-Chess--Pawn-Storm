import 'package:flutter/material.dart';

class MiniChessBoard extends StatelessWidget {
  const MiniChessBoard({super.key});

  static const _initial = [
    ['♜', '♞', '♝', '♛', '♚'],
    ['♟', '♟', '♟', '♟', '♟'],
    ['', '', '', '', ''],
    ['', '', '', '', ''],
    ['♙', '♙', '♙', '♙', '♙'],
    ['♖', '♘', '♗', '♕', '♔'],
  ];

  @override
  Widget build(BuildContext context) => AspectRatio(
        aspectRatio: 5 / 6,
        child: ClipRRect(
          borderRadius: BorderRadius.circular(14),
          child: Column(
            children: List.generate(6, (row) => Expanded(
              child: Row(
                children: List.generate(5, (col) {
                  final light = (row + col).isEven;
                  return Expanded(
                    child: Semantics(
                      label: 'Row ${6 - row}, file ${String.fromCharCode(97 + col)} ${_initial[row][col].isEmpty ? 'empty' : 'piece'}',
                      child: ColoredBox(
                        color: light ? const Color(0xFFE9E2D2) : const Color(0xFF71917D),
                        child: Center(child: Text(_initial[row][col], style: TextStyle(fontSize: 36, color: row < 2 ? const Color(0xFF17211D) : Colors.white, shadows: const [Shadow(color: Colors.black26, blurRadius: 2, offset: Offset(1, 2))]))),
                      ),
                    ),
                  );
                }),
              ),
            )),
          ),
        ),
      );
}
