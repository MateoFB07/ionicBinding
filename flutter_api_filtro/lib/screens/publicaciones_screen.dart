import 'package:flutter/material.dart';
import '../models/publicacion.dart';
import '../services/api_service.dart';

class PublicacionesScreen extends StatefulWidget {
  final bool esModoOscuro;
  final VoidCallback onAlternarTema;

  const PublicacionesScreen({
    super.key,
    required this.esModoOscuro,
    required this.onAlternarTema,
  });

  @override
  State<PublicacionesScreen> createState() => _PublicacionesScreenState();
}

class _PublicacionesScreenState extends State<PublicacionesScreen> {
  final ApiService _apiService = ApiService();
  final TextEditingController _buscadorController = TextEditingController();

  List<Publicacion> _todasLasPublicaciones = [];
  List<Publicacion> _publicacionesFiltradas = [];
  List<int> _usuariosDisponibles = [];

  String _textoBusqueda = '';
  int? _usuarioSeleccionado;
  bool _ordenDescendente = false;
  bool _cargando = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _cargarPublicaciones();
  }

  @override
  void dispose() {
    _buscadorController.dispose();
    super.dispose();
  }

  Future<void> _cargarPublicaciones() async {
    setState(() {
      _cargando = true;
      _error = null;
    });

    try {
      final publicaciones = await _apiService.obtenerPublicaciones();
      final usuarios = publicaciones.map((p) => p.userId).toSet().toList()
        ..sort();

      setState(() {
        _todasLasPublicaciones = publicaciones;
        _usuariosDisponibles = usuarios;
        _cargando = false;
      });
      _aplicarFiltros();
    } catch (e) {
      setState(() {
        _error = e.toString();
        _cargando = false;
      });
    }
  }

  void _aplicarFiltros() {
    final query = _textoBusqueda.trim().toLowerCase();
    final publicaciones = _todasLasPublicaciones.where((publicacion) {
      final coincideTexto = query.isEmpty ||
          publicacion.titulo.toLowerCase().contains(query) ||
          publicacion.contenido.toLowerCase().contains(query);
      final coincideUsuario = _usuarioSeleccionado == null ||
          publicacion.userId == _usuarioSeleccionado;

      return coincideTexto && coincideUsuario;
    }).toList();

    publicaciones.sort((a, b) {
      final resultado = a.titulo.toLowerCase().compareTo(
            b.titulo.toLowerCase(),
          );
      return _ordenDescendente ? -resultado : resultado;
    });

    setState(() {
      _publicacionesFiltradas = publicaciones;
    });
  }

  void _limpiarFiltros() {
    _buscadorController.clear();
    _textoBusqueda = '';
    _usuarioSeleccionado = null;
    _aplicarFiltros();
  }

  void _mostrarDetalle(Publicacion publicacion) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.fromLTRB(24, 0, 24, 32),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                publicacion.titulo,
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const Divider(height: 24),
              _filaDetalle('Usuario', publicacion.userId.toString()),
              _filaDetalle('Contenido', publicacion.contenido),
            ],
          ),
        );
      },
    );
  }

  Widget _filaDetalle(String etiqueta, String valor) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('$etiqueta: ',
              style: const TextStyle(fontWeight: FontWeight.bold)),
          Expanded(child: Text(valor)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Publicaciones API + Filtro'),
        actions: [
          IconButton(
            tooltip: 'Recargar datos',
            icon: const Icon(Icons.refresh),
            onPressed: _cargarPublicaciones,
          ),
          IconButton(
            tooltip: _ordenDescendente ? 'Ordenar A-Z' : 'Ordenar Z-A',
            icon: const Icon(Icons.sort_by_alpha),
            onPressed: () {
              _ordenDescendente = !_ordenDescendente;
              _aplicarFiltros();
            },
          ),
          IconButton(
            tooltip: widget.esModoOscuro ? 'Modo claro' : 'Modo oscuro',
            icon: Icon(
              widget.esModoOscuro ? Icons.light_mode : Icons.dark_mode,
            ),
            onPressed: widget.onAlternarTema,
          ),
        ],
      ),
      body: _construirCuerpo(),
    );
  }

  Widget _construirCuerpo() {
    if (_cargando) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.cloud_off, size: 48),
              const SizedBox(height: 12),
              const Text('No se pudieron cargar los datos'),
              const SizedBox(height: 8),
              Text(_error!, textAlign: TextAlign.center),
              const SizedBox(height: 16),
              FilledButton.icon(
                onPressed: _cargarPublicaciones,
                icon: const Icon(Icons.refresh),
                label: const Text('Reintentar'),
              ),
            ],
          ),
        ),
      );
    }

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
          child: TextField(
            controller: _buscadorController,
            decoration: InputDecoration(
              hintText: 'Buscar por título o contenido...',
              prefixIcon: const Icon(Icons.search),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
            onChanged: (valor) {
              _textoBusqueda = valor;
              _aplicarFiltros();
            },
          ),
        ),
        SizedBox(
          height: 44,
          child: ListView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16),
            children: [
              Padding(
                padding: const EdgeInsets.only(right: 8),
                child: FilterChip(
                  label: const Text('Todos los usuarios'),
                  selected: _usuarioSeleccionado == null,
                  onSelected: (_) {
                    _usuarioSeleccionado = null;
                    _aplicarFiltros();
                  },
                ),
              ),
              ..._usuariosDisponibles.map(
                (usuarioId) => Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: FilterChip(
                    label: Text('Usuario $usuarioId'),
                    selected: _usuarioSeleccionado == usuarioId,
                    onSelected: (seleccionado) {
                      _usuarioSeleccionado = seleccionado ? usuarioId : null;
                      _aplicarFiltros();
                    },
                  ),
                ),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: Text(
            'Mostrando ${_publicacionesFiltradas.length} de ${_todasLasPublicaciones.length} publicaciones',
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ),
        Expanded(
          child: _publicacionesFiltradas.isEmpty
              ? Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Text('No hay resultados para ese filtro.'),
                      if (_textoBusqueda.isNotEmpty ||
                          _usuarioSeleccionado != null)
                        TextButton(
                          onPressed: _limpiarFiltros,
                          child: const Text('Restablecer filtros'),
                        ),
                    ],
                  ),
                )
              : RefreshIndicator(
                  onRefresh: _cargarPublicaciones,
                  child: ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 12),
                    itemCount: _publicacionesFiltradas.length,
                    itemBuilder: (context, index) {
                      final publicacion = _publicacionesFiltradas[index];
                      return Card(
                        margin: const EdgeInsets.symmetric(vertical: 5),
                        child: ListTile(
                          leading: CircleAvatar(
                            child: Text('${publicacion.userId}'),
                          ),
                          title: Text(publicacion.titulo),
                          subtitle: Text(
                            publicacion.contenido,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                          ),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: () => _mostrarDetalle(publicacion),
                        ),
                      );
                    },
                  ),
                ),
        ),
      ],
    );
  }
}
