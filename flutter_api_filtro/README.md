# Flutter API + Filtrado (`flutter_api_filtro`)

Proyecto de ejemplo en Flutter que consume publicaciones de JSONPlaceholder ([`/posts`](https://jsonplaceholder.typicode.com/posts)) y permite buscarlas por texto, filtrarlas por usuario y ordenarlas por título.

## Estructura del proyecto

```text
lib/
├── main.dart                     # Punto de entrada y configuración de temas (Oscuro / Claro)
├── models/
│   └── publicacion.dart          # Modelo de datos y parseo JSON
├── services/
│   └── api_service.dart          # Llamada HTTP GET con control de errores
└── screens/
    └── publicaciones_screen.dart # Pantalla principal con buscador, filtros y lista
```

## Cómo ejecutarlo en Visual Studio Code (Windows)

1. **Descomprime** este archivo ZIP en tu equipo.
2. Abre la carpeta `flutter_api_filtro` en **Visual Studio Code** (*File > Open Folder*).
3. Abre la terminal integrada (`Ctrl + ñ`) y ejecuta estos dos comandos:

```bash
flutter create .
flutter pub get
```

> **Nota:** `flutter create .` genera automáticamente las carpetas de plataforma (`web/`, `windows/`, `android/`, etc.) adaptadas a tu versión exacta del SDK de Flutter, **sin sobrescribir** el código de `lib/` ni `pubspec.yaml`.

4. Ejecuta la aplicación en **Chrome** (sin necesidad de emulador ni móvil):

```bash
flutter run -d chrome
```

También puedes pulsar **F5** en VS Code eligiendo **Chrome (web-javascript)** o **Windows (windows-x64)** en la barra inferior derecha.
