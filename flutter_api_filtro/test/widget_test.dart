import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_api_filtro/models/publicacion.dart';

void main() {
  test('Publicacion.fromJson convierte los datos de la API', () {
    final publicacion = Publicacion.fromJson({
      'id': 1,
      'userId': 2,
      'title': 'Título de prueba',
      'body': 'Contenido de prueba',
    });

    expect(publicacion.id, 1);
    expect(publicacion.userId, 2);
    expect(publicacion.titulo, 'Título de prueba');
    expect(publicacion.contenido, 'Contenido de prueba');
  });
}
