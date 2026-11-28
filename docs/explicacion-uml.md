# Explicación del Diagrama de Clases y Patrones Aplicados

## 1. Patrón Strategy (AgenteIA e IAStrategy)
- *Propósito:* Desacoplar la clase AgenteIA de la implementación concreta de cada proveedor de modelos de lenguaje (LLM).
- *Implementación:* AgenteIA mantiene una referencia a la interfaz abstracta IAStrategy, implementada por OpenAIStrategy, GeminiStrategy y LocalModelStrategy. Esto permite intercambiar el proveedor en tiempo de ejecución sin modificar el código de AgenteIA.

## 2. Patrón Abstract Factory & Factory Method (FabricaAutor y RespuestaFactory)
- *Propósito:* Encapsular la lógica de instanciación y configuración de los distintos autores (FabricaUser y FabricaAgIA) y abstraer la creación polimórfica de respuestas (UserResponse vs AgenteIAResponse).

## 3. Cardinalidades de Dominio
- *Autor $\to$ Pregunta:* 1 a 0..*
- *Categoria $\to$ Pregunta:* 1 a 0..* (cada pregunta pertenece a una única categoría)
- *Pregunta $\leftrightarrow$ Tag:* Muchos a muchos asegurando al menos 1..* etiquetas por pregunta.
- *Pregunta $\to$ Respuesta:* 1 a 0..*