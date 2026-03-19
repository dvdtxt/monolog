# monolog

Entre monologo y blog: monolog 🤔

## El setup:

Ejecutar el docker compose:
```bash
docker compose up --build
```
Y despues de eso ya esta disponible en el puerto 8000 del host:

> http://localhost:8000

## Para escribir:

Solo hay que dejar los ficheros *.md* en la carpeta *post/*
Eso si, tienen que cumplir el siguiente encabezado:

```yaml
---
title: "El titulo"
date: 2025-03-18
description: "Desdcripcion breve de una linea al poder ser"
draft: false        # Si es un borrador o no, si es un borrador, no se muestra.
---

# Contenido
blabla lorem ipsum no se que mas
```

El nombre del archivo se convierte a la parte de la url:
`posts/my-post.md` → `/my-post`

## Markdown y como usarlo:

- **Negrita** e *Italiano*
- `codigo en la misma linea` o bloques completos con coloreado usando ``` -codigo- ```.
- <kbd>keyboard</kbd> shortcuts via html `<kbd>` tags
- imagenes y urls normales.
- Tablas y listas propias de Markdown (usando | + * )
- Lineas horizontales o separadores -> ---------

## Configuracion:

Configurar las variables de entorno, o dentro del docker-compose.yaml"

| variable           | default      | description           |
|--------------------|--------------|-----------------------|
| `BLOG_TITLE`       | `mi blog`    | sera el header        |
| `BLOG_AUTHOR`      | _(quien)_    | sera el footer        |
| `BLOG_DESCRIPTION` | _(el que)_   | tag en el header      |
| `POSTS_DIR`        | `posts`      | ruta a la carpeta     |

## Desarrollo:
La carpeta con los posts se monta como volumen asi que se pueden agregar-quitar y modificar sin necesidad de volver a construir la imagen, o hacer restart en el contenedor.

```bash
# para reconstruir si se cambia algo del codigo del motor
docker compose up --build -d
```
