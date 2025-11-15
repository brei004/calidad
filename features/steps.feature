# language: es
Característica: Sistema de Red Social de Herramientas

  
  # HU1: Buscar y filtrar herramientas
  
  Escenario: Búsqueda exitosa de herramienta con filtros
    Dado que el usuario "Luis" está en la página de búsqueda
    Y existen las siguientes herramientas disponibles:
      | nombre             | categoria | potencia | ubicacion  | precio_dia | disponible_desde | disponible_hasta |
      | Taladro Percutor   | Taladros  | 850W     | San Isidro | 25.00      | 2025-11-10       | 2025-11-20       |
      | Lijadora Orbital   | Lijadoras | 300W     | Miraflores | 18.00      | 2025-11-10       | 2025-11-15       |
      | Taladro Industrial | Taladros  | 1200W    | San Isidro | 35.00      | 2025-11-10       | 2025-11-18       |
    Cuando busca herramientas con los siguientes filtros:
      | ubicacion  | categoria | potencia_min | fecha_inicio | fecha_fin  |
      | San Isidro | Taladros  | 800W         | 2025-11-12   | 2025-11-14 |
    Entonces el sistema debe mostrar 2 resultados
    Y el resultado debe incluir "Taladro Percutor"
    Y el resultado debe incluir "Taladro Industrial"
    Y el precio total estimado para 3 días debe mostrarse
    Y el tiempo de respuesta debe ser menor a 2 segundos

  
  # HU2: Publicar herramienta con reglas
  
  Escenario: Publicación exitosa de herramienta con configuración de mora
    Dado que el propietario "Carla" ha completado su verificación KYC
    Y está en el formulario de publicación de herramienta
    Cuando ingresa los siguientes datos de la herramienta:
      | campo            | valor             |
      | nombre           | Sierra Circular Bosch |
      | categoria        | Sierras           |
      | precio_dia       | 30.00             |
      | deposito         | 250.00            |
      | mora_por_hora    | 15.00             |
      | tope_mora        | 150.00            |
      | disponible_desde | 2025-11-15        |
      | disponible_hasta | 2025-12-15        |
    Y sube 5 fotografías de la herramienta
    Y completa la descripción y estado de la herramienta
    Entonces el sistema debe crear la publicación exitosamente
    Y la herramienta debe estar visible en el marketplace
    Y debe mostrar claramente la política de mora configurada
    Y el calendario de disponibilidad debe reflejar las fechas ingresadas

  
  # HU3: Reservar y pagar alquiler
  
  Escenario: Reserva exitosa con pago y retención de garantía
    Dado que el arrendatario "Luis" está autenticado
    Y ha seleccionado la herramienta "Taladro Percutor" de "Carla"
    Y la herramienta está disponible del "2025-11-12" al "2025-11-14"
    Y el precio es "S/ 25.00" por día con depósito de "S/ 300.00"
    Cuando solicita reservar del "2025-11-12" al "2025-11-14"
    Y acepta los términos del contrato digital
    Y procesa el pago con tarjeta válida
    Entonces el sistema debe crear la reserva "ALQ-2001"
    Y debe retener el depósito de "S/ 300.00"
    Y debe bloquear el calendario de la herramienta para esas fechas
    Y debe generar un contrato digital firmado
    Y debe enviar notificaciones a ambas partes
    Y debe mostrar el estado "Reservado - Pendiente de entrega"

  
  # HU4: Extender plazo de alquiler
  
  Escenario: Extensión automática aprobada sin conflicto
    Dado que existe un alquiler activo "ALQ-2001"
    Y el alquiler tiene fecha límite "2025-11-14 18:00"
    Y no hay reservas posteriores para esta herramienta
    Y el arrendatario "Luis" ha iniciado sesión
    Cuando solicita extensión hasta "2025-11-16 18:00"
    Entonces el sistema debe aprobar automáticamente la extensión
    Y debe actualizar la fecha límite a "2025-11-16 18:00"
    Y debe calcular y cobrar el costo adicional de 2 días
    Y debe notificar al propietario de la extensión
    Y debe actualizar el calendario bloqueando los días adicionales

  
  # HU5: Devolver herramienta
  
  Escenario: Devolución tardía con cálculo de mora
    Dado que existe un alquiler "ALQ-2001" para la herramienta "Taladro Percutor"
    Y el alquiler inició el "2025-11-12 10:00"
    Y la fecha límite de devolución es "2025-11-14 18:00"
    Y el depósito de garantía es "S/ 300.00"
    Y la tarifa de mora es "S/ 20.00" por hora con tope "S/ 200.00"
    Cuando el arrendatario inicia el check-out a las "2025-11-14 21:30"
    Y sube 3 fotografías del estado de la herramienta
    Y completa el checklist sin reportar daños
    Entonces el sistema debe calcular mora de "S/ 80.00" por 4 horas de retraso
    Y debe liberar garantía parcial de "S/ 220.00"
    Y debe cambiar el estado del alquiler a "Devuelto con mora"
    Y debe registrar las fotografías como evidencia
    Y debe actualizar el historial del arrendatario

  
  # HU6: Venta de insumos ligados al alquiler
  
  Escenario: Compra de insumos compatibles durante el alquiler
    Dado que el arrendatario "Luis" tiene un alquiler activo de "Taladro Percutor"
    Y está en la página de detalles del alquiler
    Cuando visualiza los insumos compatibles sugeridos
    Entonces el sistema debe mostrar:
      | insumo           | precio | stock | compatible_con   |
      | Brocas metal 5mm | 12.50  | 25    | Taladro Percutor |
      | Brocas concreto  | 18.00  | 15    | Taladro Percutor |
      | Lijas grano 80   | 8.50   | 40    | Taladro Percutor |
    Cuando agrega al carrito "Brocas metal 5mm" cantidad 2
    Y agrega al carrito "Lijas grano 80" cantidad 1
    Y procede al pago de insumos
    Entonces el sistema debe procesar la compra exitosamente
    Y debe mostrar total de "S/ 33.50"
    Y debe actualizar el stock en tiempo real
    Y debe ofrecer opciones de entrega o retiro

  
  # HU7: Contratar operario con herramienta
  
  Escenario: Reserva exitosa de operaria con herramienta
    Dado que el usuario "Luis" está buscando servicio de operario
    Y la operaria "Nancy" ofrece servicio con "Rotomartillo Profesional"
    Y tiene rating de 4.8 estrellas
    Y tiene disponibilidad el "2025-11-15"
    Y su tarifa es "S/ 80.00" por hora con mínimo 4 horas
    Cuando solicita reserva para "2025-11-15" de "09:00" a "14:00" (5 horas)
    Y especifica la ubicación "Av. Arequipa 1234, Miraflores"
    Y describe el trabajo "Instalación de anclajes en concreto"
    Y acepta las condiciones del servicio
    Y procesa el pago de "S/ 400.00"
    Entonces el sistema debe crear la reserva de servicio "SRV-3001"
    Y debe notificar a la operaria con detalles de ubicación y trabajo
    Y debe requerir check-in geolocalizado al inicio
    Y debe permitir parte de trabajo con fotos
    Y debe cambiar estado a "Servicio programado"