class Publicacion {
  final int id;
  final int userId;
  final String titulo;
  final String contenido;

  const Publicacion({
    required this.id,
    required this.userId,
    required this.titulo,
    required this.contenido,
  });

  factory Publicacion.fromJson(Map<String, dynamic> json) {
    return Publicacion(
      id: json['id'] as int? ?? 0,
      userId: json['userId'] as int? ?? 0,
      titulo: json['title'] as String? ?? 'Sin título',
      contenido: json['body'] as String? ?? '',
    );
  }
}
