import 'package:flutter/material.dart';
import 'screens/publicaciones_screen.dart';

void main() {
  runApp(const MiAppApi());
}

class MiAppApi extends StatefulWidget {
  const MiAppApi({super.key});

  @override
  State<MiAppApi> createState() => _MiAppApiState();
}

class _MiAppApiState extends State<MiAppApi> {
  ThemeMode _themeMode = ThemeMode.dark;

  void _alternarTema() {
    setState(() {
      _themeMode =
          _themeMode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Publicaciones API + Filtro',
      debugShowCheckedModeBanner: false,
      themeMode: _themeMode,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: Colors.indigo,
        brightness: Brightness.light,
      ),
      darkTheme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: Colors.indigo,
        brightness: Brightness.dark,
      ),
      home: PublicacionesScreen(
        esModoOscuro: _themeMode == ThemeMode.dark,
        onAlternarTema: _alternarTema,
      ),
    );
  }
}
