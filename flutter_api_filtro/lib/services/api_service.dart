import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/publicacion.dart';

class ApiService {
  static const String _baseUrl = 'https://jsonplaceholder.typicode.com';

  Future<List<Publicacion>> obtenerPublicaciones() async {
    final uri = Uri.parse('$_baseUrl/posts');

    final response = await http.get(
      uri,
      headers: {'Accept': 'application/json'},
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body) as List<dynamic>;
      return data
          .map((item) => Publicacion.fromJson(item as Map<String, dynamic>))
          .toList();
    } else {
      throw Exception('Error al cargar datos (HTTP ${response.statusCode})');
    }
  }
}
