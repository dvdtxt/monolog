---
title: "Hola, mundo"
date: 2026-03-18
description: "un post de ejemplo para ver que se puede hacer con monolog"
---

Esto es texto, normal y corriente, minimalista (-> sin tildes).

Texto negro sobre un fondo blanco si es de dia.
Texto blanco sobre un fondo negro si es de noche.
Al reves si eres un psicopata.

## Titulos

Los titulos se crean a partir de almohadillas (#) y texto (titulo)

Titulo principal  -> # Principal (este no mostrara #)
Titulo medio	  -> ## Medio
Titulo mini 	  -> ### Titulo mini 

## Bloques de codigo

Codigo en linea: `print("hola")` y la linea de texto sigue como si no hubiera pasado nada.

Ahora un bloque, con mas texto, apartado, y con colorines:

```python
def saludo(nombre: str) -> str:
    # funcion para saludar
    return f"Hola, {nombre}!"
print(saludo("Juan"))
```

## Otros formatos

Para que parezcan telcas -> <kbd\> Texto <\kbd>
Y se ve algo asi:
<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>supr</kbd>

Tambien se pueden usar los asteriscos (\*): 
Para marcar en negrita, usando 2 antes y despues de la palabra:
\*\*asi\*\* -> **Asi**

Tambien se puede escribit en italiano (italics, es un chiste malo), poniendo solo uno:
\*Italiano\* -> *Italiano*

Tambien se puede tanchar usando la virgulilla (esto no es un chiste, pero lo parece):
\~\~Tachado\~\~ -> ~~Tachado~~

## Imagenes
Las imagenes se muestran con un miniborde, sin decoraciones:

![El jardin de las delicias, El Bosco 1500-1505, Pintura al óleo sobre tabla](https://placehold.co/600x200/f0f0ee/888?text=image)

## Citas y separadores

Agregando un solo simbolo de mayor-que (\>), se convierte una parte sencilla del texto en algo un poco mas importante:

> Con los dedos de las manos...

Y juntando un monton (3 o mas) de guinoes (-) se genera un separador.

Esto 👉 \-\-\- se ve asi 👇

---

## Listas
Sin ordenar:
- tres
- seis
- catorce

Ordenado:
1. Uno 
2. Dos
3. Tres

## Tablas
Se construyen a base de estas barras horizontales |

| nombre | version | notas |
| - | - | - |
| cosa 1 | 0.11 | web |
| cosa 2  | 2.22 | basededatos |
| cosa 3 | 33.3 | ah |

---

Y eso es todo.
