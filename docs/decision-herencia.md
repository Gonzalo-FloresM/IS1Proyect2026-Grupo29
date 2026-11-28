# Decisión de Diseño: Herencia Polimórfica en SQLAlchemy (Joined Table Inheritance)

Para mapear la jerarquía de clases del diagrama UML (Autor -> User -> [Usuario, Admin] y Autor -> AgenteIA, así como Respuesta -> [UserResponse, AgenteIAResponse]), se eligió *Joined Table Inheritance* (Herencia de Tablas Unidas) en SQLAlchemy.

## Justificación
1. *Normalización y ausencia de valores nulos:* Cada subclase posee su propia tabla en la base de datos con una clave primaria que es a su vez clave foránea hacia la tabla padre (autor.id o respuesta.id), evitando columnas llenas de NULL propias del patrón Single Table Inheritance.
2. *Polimorfismo nativo:* Mediante la columna discriminadora (tipo_autor y tipo_respuesta), SQLAlchemy instancia automáticamente la clase Python concreta (Admin, Usuario, AgenteIA) al consultar Autor.query.all().
3. *Integridad referencial:* Pregunta y Respuesta apuntan directamente a autor.id, permitiendo que tanto usuarios humanos como agentes de IA participen de forma uniforme en el sistema.