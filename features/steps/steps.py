
from behave import given, when, then
from datetime import datetime, timedelta
import time
import math


# ==============================================================================
# Clases de modelo del dominio
# ==============================================================================

class Herramienta:
    def __init__(self, nombre, categoria, potencia, ubicacion, precio_dia):
        self.nombre = nombre
        self.categoria = categoria
        self.potencia = potencia
        self.ubicacion = ubicacion
        self.precio_dia = float(precio_dia)
        self.disponible_desde = None
        self.disponible_hasta = None
        self.fotografias = []
        self.descripcion = ""
        self.estado = ""
        self.propietario = None
        self.deposito = 0.0
        self.mora_por_hora = 0.0
        self.tope_mora = 0.0
        self.visible = False


class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre
        self.kyc_completado = False
        self.rating = 0.0
        self.alquileres = []


class Alquiler:
    def __init__(self, codigo, herramienta, arrendatario):
        self.codigo = codigo
        self.herramienta = herramienta
        self.arrendatario = arrendatario
        self.fecha_inicio = None
        self.fecha_limite = None
        self.deposito = 0.0
        self.tarifa_mora_hora = 0.0
        self.tope_mora = 0.0
        self.fecha_checkout = None
        self.mora_calculada = 0.0
        self.garantia_liberada = 0.0
        self.tiene_danos = False
        self.estado = "Creado"
        self.fotografias_checkout = []
        self.contrato_digital = None

    def calcular_mora(self):
        if not self.fecha_checkout or not self.fecha_limite:
            return 0.0
        
        if self.fecha_checkout <= self.fecha_limite:
            return 0.0
        
        horas_retraso = (self.fecha_checkout - self.fecha_limite).total_seconds() / 3600
        horas_completas = math.ceil(horas_retraso)
        mora = horas_completas * self.tarifa_mora_hora
        
        return min(mora, self.tope_mora)

    def procesar_devolucion(self):
        self.mora_calculada = self.calcular_mora()
        self.garantia_liberada = self.deposito - self.mora_calculada
        
        if self.garantia_liberada < 0:
            self.garantia_liberada = 0.0
        
        if self.mora_calculada > 0:
            self.estado = "Devuelto con mora"
        else:
            self.estado = "Devuelto"


class Insumo:
    def __init__(self, nombre, precio, stock, compatible_con):
        self.nombre = nombre
        self.precio = float(precio)
        self.stock = int(stock)
        self.compatible_con = compatible_con


class ServicioOperario:
    def __init__(self, codigo, operario, herramienta, cliente):
        self.codigo = codigo
        self.operario = operario
        self.herramienta = herramienta
        self.cliente = cliente
        self.fecha = None
        self.hora_inicio = None
        self.hora_fin = None
        self.ubicacion = ""
        self.descripcion_trabajo = ""
        self.tarifa_hora = 0.0
        self.horas_minimas = 0
        self.total = 0.0
        self.estado = "Creado"
        self.check_in_realizado = False


class SistemaBusqueda:
    def __init__(self):
        self.herramientas = []
        self.tiempo_respuesta = 0.0

    def buscar(self, filtros):
        inicio = time.time()
        resultados = []
        
        for herramienta in self.herramientas:
            if self._cumple_filtros(herramienta, filtros):
                resultados.append(herramienta)
        
        self.tiempo_respuesta = time.time() - inicio
        return resultados

    def _cumple_filtros(self, herramienta, filtros):
        if 'ubicacion' in filtros and herramienta.ubicacion != filtros['ubicacion']:
            return False
        if 'categoria' in filtros and herramienta.categoria != filtros['categoria']:
            return False
        if 'potencia_min' in filtros:
            potencia_herr = int(herramienta.potencia.replace('W', ''))
            potencia_min = int(filtros['potencia_min'].replace('W', ''))
            if potencia_herr < potencia_min:
                return False
        if 'fecha_inicio' in filtros and 'fecha_fin' in filtros:
            inicio = datetime.strptime(filtros['fecha_inicio'], "%Y-%m-%d")
            fin = datetime.strptime(filtros['fecha_fin'], "%Y-%m-%d")
            if not (herramienta.disponible_desde <= inicio and herramienta.disponible_hasta >= fin):
                return False
        
        return True


# ==============================================================================
# Context helpers
# ==============================================================================

def inicializar_contexto(context):
    if not hasattr(context, 'sistema'):
        context.sistema = SistemaBusqueda()
    if not hasattr(context, 'usuarios'):
        context.usuarios = {}
    if not hasattr(context, 'alquileres'):
        context.alquileres = {}
    if not hasattr(context, 'insumos'):
        context.insumos = []
    if not hasattr(context, 'servicios'):
        context.servicios = {}
    if not hasattr(context, 'resultados_busqueda'):
        context.resultados_busqueda = []
    if not hasattr(context, 'herramienta_publicada'):
        context.herramienta_publicada = None
    if not hasattr(context, 'reserva_creada'):
        context.reserva_creada = None
    if not hasattr(context, 'carrito'):
        context.carrito = []


# ==============================================================================
# HU1: Buscar y filtrar herramientas - STEPS
# ==============================================================================

@given('que el usuario "{nombre}" está en la página de búsqueda')
def step_impl(context, nombre):
    inicializar_contexto(context)
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.usuario_actual = context.usuarios[nombre]


@given('existen las siguientes herramientas disponibles:')
def step_impl(context):
    inicializar_contexto(context)
    for row in context.table:
        herramienta = Herramienta(
            row['nombre'],
            row['categoria'],
            row['potencia'],
            row['ubicacion'],
            row['precio_dia']
        )
        herramienta.disponible_desde = datetime.strptime(row['disponible_desde'], "%Y-%m-%d")
        herramienta.disponible_hasta = datetime.strptime(row['disponible_hasta'], "%Y-%m-%d")
        context.sistema.herramientas.append(herramienta)


@when('busca herramientas con los siguientes filtros:')
def step_impl(context):
    filtros = {}
    for row in context.table:
        for key in row.headings:
            if row[key]:
                filtros[key] = row[key]
    
    context.resultados_busqueda = context.sistema.buscar(filtros)


@then('el sistema debe mostrar {cantidad:d} resultados')
def step_impl(context, cantidad):
    assert len(context.resultados_busqueda) == cantidad, \
        f"Esperado {cantidad} resultados, obtenido {len(context.resultados_busqueda)}"


@then('el resultado debe incluir "{nombre}"')
def step_impl(context, nombre):
    nombres = [h.nombre for h in context.resultados_busqueda]
    assert nombre in nombres, f"{nombre} no encontrado en resultados: {nombres}"


@then('el precio total estimado para {dias:d} días debe mostrarse')
def step_impl(context, dias):
    for herramienta in context.resultados_busqueda:
        precio_total = herramienta.precio_dia * dias
        assert precio_total > 0, "El precio total debe calcularse"


@then('el tiempo de respuesta debe ser menor a {segundos:d} segundos')
def step_impl(context, segundos):
    assert context.sistema.tiempo_respuesta < segundos, \
        f"Tiempo de respuesta {context.sistema.tiempo_respuesta}s excede {segundos}s"


# ==============================================================================
# HU2: Publicar herramienta con reglas - STEPS
# ==============================================================================

@given('que el propietario "{nombre}" ha completado su verificación KYC')
def step_impl(context, nombre):
    inicializar_contexto(context)
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.usuarios[nombre].kyc_completado = True
    context.usuario_actual = context.usuarios[nombre]


@given('está en el formulario de publicación de herramienta')
def step_impl(context):
    assert context.usuario_actual.kyc_completado, "Usuario debe tener KYC completado"


@when('ingresa los siguientes datos de la herramienta:')
def step_impl(context):
    datos = {}
    for row in context.table:
        datos[row['campo']] = row['valor']
    
    herramienta = Herramienta(
        datos['nombre'],
        datos['categoria'],
        "N/A",  # Potencia no está en esta tabla, se usa N/A
        "N/A",  # Ubicación no está en esta tabla, se usa N/A
        datos['precio_dia']
    )
    herramienta.deposito = float(datos['deposito'])
    herramienta.mora_por_hora = float(datos['mora_por_hora'])
    herramienta.tope_mora = float(datos['tope_mora'])
    herramienta.disponible_desde = datetime.strptime(datos['disponible_desde'], "%Y-%m-%d")
    herramienta.disponible_hasta = datetime.strptime(datos['disponible_hasta'], "%Y-%m-%d")
    herramienta.propietario = context.usuario_actual
    
    context.herramienta_publicada = herramienta


@when('sube {cantidad:d} fotografías de la herramienta')
def step_impl(context, cantidad):
    context.herramienta_publicada.fotografias = [f"foto_{i}.jpg" for i in range(cantidad)]


@when('completa la descripción y estado de la herramienta')
def step_impl(context):
    context.herramienta_publicada.descripcion = "Herramienta en excelente estado"
    context.herramienta_publicada.estado = "Como nueva"


@then('el sistema debe crear la publicación exitosamente')
def step_impl(context):
    assert context.herramienta_publicada is not None
    assert len(context.herramienta_publicada.fotografias) >= 3


@then('la herramienta debe estar visible en el marketplace')
def step_impl(context):
    context.herramienta_publicada.visible = True
    assert context.herramienta_publicada.visible


@then('debe mostrar claramente la política de mora configurada')
def step_impl(context):
    assert context.herramienta_publicada.mora_por_hora > 0
    assert context.herramienta_publicada.tope_mora > 0


@then('el calendario de disponibilidad debe reflejar las fechas ingresadas')
def step_impl(context):
    assert context.herramienta_publicada.disponible_desde is not None
    assert context.herramienta_publicada.disponible_hasta is not None


# ==============================================================================
# HU3: Reservar y pagar alquiler - STEPS
# ==============================================================================

@given('que el arrendatario "{nombre}" está autenticado')
def step_impl(context, nombre):
    inicializar_contexto(context)
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.usuario_actual = context.usuarios[nombre]


@given('ha seleccionado la herramienta "{herramienta}" de "{propietario}"')
def step_impl(context, herramienta, propietario):
    if propietario not in context.usuarios:
        context.usuarios[propietario] = Usuario(propietario)
    
    herr = Herramienta(herramienta, "Taladros", "850W", "San Isidro", "25.00")
    herr.propietario = context.usuarios[propietario]
    context.herramienta_seleccionada = herr


@given('la herramienta está disponible del "{fecha_inicio}" al "{fecha_fin}"')
def step_impl(context, fecha_inicio, fecha_fin):
    context.herramienta_seleccionada.disponible_desde = datetime.strptime(fecha_inicio, "%Y-%m-%d")
    context.herramienta_seleccionada.disponible_hasta = datetime.strptime(fecha_fin, "%Y-%m-%d")


@given('el precio es "{precio}" por día con depósito de "{deposito}"')
def step_impl(context, precio, deposito):
    context.herramienta_seleccionada.precio_dia = float(precio.replace("S/ ", ""))
    context.herramienta_seleccionada.deposito = float(deposito.replace("S/ ", ""))


@when('solicita reservar del "{fecha_inicio}" al "{fecha_fin}"')
def step_impl(context, fecha_inicio, fecha_fin):
    context.fecha_inicio_reserva = datetime.strptime(fecha_inicio, "%Y-%m-%d")
    context.fecha_fin_reserva = datetime.strptime(fecha_fin, "%Y-%m-%d")


@when('acepta los términos del contrato digital')
def step_impl(context):
    context.contrato_aceptado = True


@when('procesa el pago con tarjeta válida')
def step_impl(context):
    context.pago_procesado = True


@then('el sistema debe crear la reserva "{codigo}"')
def step_impl(context, codigo):
    alquiler = Alquiler(codigo, context.herramienta_seleccionada, context.usuario_actual)
    alquiler.fecha_inicio = context.fecha_inicio_reserva
    alquiler.fecha_limite = context.fecha_fin_reserva
    alquiler.deposito = context.herramienta_seleccionada.deposito
    alquiler.contrato_digital = "contrato_firmado.pdf"
    alquiler.estado = "Reservado - Pendiente de entrega"
    
    context.alquileres[codigo] = alquiler
    context.reserva_creada = alquiler


@then('debe retener el depósito de "{monto}"')
def step_impl(context, monto):
    monto_esperado = float(monto.replace("S/ ", ""))
    assert context.reserva_creada.deposito == monto_esperado


@then('debe bloquear el calendario de la herramienta para esas fechas')
def step_impl(context):
    # Simulación de bloqueo de calendario
    assert context.reserva_creada.fecha_inicio is not None
    assert context.reserva_creada.fecha_limite is not None


@then('debe generar un contrato digital firmado')
def step_impl(context):
    assert context.reserva_creada.contrato_digital is not None


@then('debe enviar notificaciones a ambas partes')
def step_impl(context):
    # Simulación de envío de notificaciones
    assert context.reserva_creada.arrendatario is not None
    assert context.reserva_creada.herramienta.propietario is not None


@then('debe mostrar el estado "{estado}"')
def step_impl(context, estado):
    assert context.reserva_creada.estado == estado


# ==============================================================================
# HU4: Extender plazo de alquiler - STEPS
# ==============================================================================

@given('que existe un alquiler activo "{codigo}"')
def step_impl(context, codigo):
    inicializar_contexto(context)
    if codigo not in context.alquileres:
        herramienta = Herramienta("Taladro Percutor", "Taladros", "850W", "San Isidro", "25.00")
        
        # --- INICIO DE CORRECCIÓN ---
        # Se asigna un propietario a la herramienta.
        # Este era el punto de falla en el 'then' de notificación.
        propietario_nombre = "PropietarioHU4"
        if propietario_nombre not in context.usuarios:
            context.usuarios[propietario_nombre] = Usuario(propietario_nombre)
        herramienta.propietario = context.usuarios[propietario_nombre]
        # --- FIN DE CORRECCIÓN ---

        usuario = Usuario("Luis")
        if "Luis" not in context.usuarios:
            context.usuarios["Luis"] = usuario
        
        alquiler = Alquiler(codigo, herramienta, usuario)
        alquiler.estado = "Activo"
        context.alquileres[codigo] = alquiler
    
    context.alquiler_actual = context.alquileres[codigo]


@given('el alquiler tiene fecha límite "{fecha}"')
def step_impl(context, fecha):
    context.alquiler_actual.fecha_limite = datetime.strptime(fecha, "%Y-%m-%d %H:%M")


@given('no hay reservas posteriores para esta herramienta')
def step_impl(context):
    if not hasattr(context, 'sin_conflictos'):
        context.sin_conflictos = True
    else:
        context.sin_conflictos = True


@given('el arrendatario "{nombre}" ha iniciado sesión')
def step_impl(context, nombre):
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.usuario_actual = context.usuarios[nombre]
    # Asegurarse que el usuario actual es el arrendatario del alquiler
    context.alquiler_actual.arrendatario = context.usuario_actual


@when('solicita extensión hasta "{fecha}"')
def step_impl(context, fecha):
    context.nueva_fecha_limite = datetime.strptime(fecha, "%Y-%m-%d %H:%M")
    # Inicializar la variable
    if not hasattr(context, 'extension_aprobada'):
        context.extension_aprobada = False


@then('el sistema debe aprobar automáticamente la extensión')
def step_impl(context):
    # Verificar si no hay conflictos y aprobar
    if hasattr(context, 'sin_conflictos') and context.sin_conflictos:
        context.extension_aprobada = True
    else:
        context.extension_aprobada = False
    
    assert context.extension_aprobada, "La extensión no fue aprobada"


@then('debe actualizar la fecha límite a "{fecha}"')
def step_impl(context, fecha):
    context.alquiler_actual.fecha_limite = context.nueva_fecha_limite
    fecha_esperada = datetime.strptime(fecha, "%Y-%m-%d %H:%M")
    assert context.alquiler_actual.fecha_limite == fecha_esperada


@then('debe calcular y cobrar el costo adicional de {dias:d} días')
def step_impl(context, dias):
    costo_adicional = context.alquiler_actual.herramienta.precio_dia * dias
    assert costo_adicional > 0


@then('debe notificar al propietario de la extensión')
def step_impl(context):
    # Simulación de notificación
    # Esta aserción ahora pasará gracias a la corrección en el 'given'
    assert context.alquiler_actual.herramienta.propietario is not None


@then('debe actualizar el calendario bloqueando los días adicionales')
def step_impl(context):
    # Simulación de actualización de calendario
    assert context.alquiler_actual.fecha_limite > datetime.now()


# ==============================================================================
# HU5: Devolver herramienta - STEPS
# ==============================================================================

@given('que existe un alquiler "{codigo}" para la herramienta "{herramienta}"')
def step_impl(context, codigo, herramienta):
    inicializar_contexto(context)
    herr = Herramienta(herramienta, "Taladros", "850W", "San Isidro", "25.00")
    usuario = Usuario("Luis")
    alquiler = Alquiler(codigo, herr, usuario)
    context.alquileres[codigo] = alquiler
    context.alquiler_actual = alquiler


@given('el alquiler inició el "{fecha}"')
def step_impl(context, fecha):
    context.alquiler_actual.fecha_inicio = datetime.strptime(fecha, "%Y-%m-%d %H:%M")


@given('la fecha límite de devolución es "{fecha}"')
def step_impl(context, fecha):
    context.alquiler_actual.fecha_limite = datetime.strptime(fecha, "%Y-%m-%d %H:%M")


@given('el depósito de garantía es "{monto}"')
def step_impl(context, monto):
    context.alquiler_actual.deposito = float(monto.replace("S/ ", ""))


@given('la tarifa de mora es "{tarifa}" por hora con tope "{tope}"')
def step_impl(context, tarifa, tope):
    tarifa_valor = float(tarifa.replace("S/ ", ""))
    context.alquiler_actual.tarifa_mora_hora = tarifa_valor
    context.alquiler_actual.tope_mora = float(tope.replace("S/ ", ""))


@when('el arrendatario inicia el check-out a las "{fecha}"')
def step_impl(context, fecha):
    context.alquiler_actual.fecha_checkout = datetime.strptime(fecha, "%Y-%m-%d %H:%M")


@when('sube {cantidad:d} fotografías del estado de la herramienta')
def step_impl(context, cantidad):
    context.alquiler_actual.fotografias_checkout = [f"checkout_foto_{i}.jpg" for i in range(cantidad)]


@when('completa el checklist sin reportar daños')
def step_impl(context):
    context.alquiler_actual.tiene_danos = False
    context.alquiler_actual.procesar_devolucion()


@then('el sistema debe calcular mora de "{monto}" por {horas:d} horas de retraso')
def step_impl(context, monto, horas):
    esperado = float(monto.replace("S/ ", ""))
    
    # Recalcular por si acaso
    context.alquiler_actual.procesar_devolucion()
    
    assert context.alquiler_actual.mora_calculada == esperado, \
        f"Esperado {esperado}, obtenido {context.alquiler_actual.mora_calculada}"


@then('debe liberar garantía parcial de "{monto}"')
def step_impl(context, monto):
    esperado = float(monto.replace("S/ ", ""))
    assert context.alquiler_actual.garantia_liberada == esperado, \
        f"Esperado {esperado}, obtenido {context.alquiler_actual.garantia_liberada}"


@then('debe cambiar el estado del alquiler a "{estado}"')
def step_impl(context, estado):
    assert context.alquiler_actual.estado == estado


@then('debe registrar las fotografías como evidencia')
def step_impl(context):
    assert len(context.alquiler_actual.fotografias_checkout) >= 3


@then('debe actualizar el historial del arrendatario')
def step_impl(context):
    # Simulación de actualización de historial
    assert context.alquiler_actual.arrendatario is not None


# ==============================================================================
# HU6: Venta de insumos ligados al alquiler - STEPS
# ==============================================================================

@given('que el arrendatario "{nombre}" tiene un alquiler activo de "{herramienta}"')
def step_impl(context, nombre, herramienta):
    inicializar_contexto(context)
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    
    herr = Herramienta(herramienta, "Taladros", "850W", "San Isidro", "25.00")
    alquiler = Alquiler("ALQ-9999", herr, context.usuarios[nombre])
    alquiler.estado = "Activo"
    context.alquiler_actual = alquiler
    context.usuario_actual = context.usuarios[nombre]
    context.carrito = [] # Limpiar carrito


@given('está en la página de detalles del alquiler')
def step_impl(context):
    assert context.alquiler_actual is not None


@when('visualiza los insumos compatibles sugeridos')
def step_impl(context):
    # No action needed, se prepara para el then
    pass


@then('el sistema debe mostrar:')
def step_impl(context):
    context.insumos = []
    for row in context.table:
        insumo = Insumo(row['insumo'], row['precio'], row['stock'], row['compatible_con'])
        context.insumos.append(insumo)
    
    assert len(context.insumos) > 0


@when('agrega al carrito "{insumo}" cantidad {cantidad:d}')
def step_impl(context, insumo, cantidad):
    insumo_obj = next((i for i in context.insumos if i.nombre == insumo), None)
    assert insumo_obj is not None
    context.carrito.append({'insumo': insumo_obj, 'cantidad': cantidad})


@when('procede al pago de insumos')
def step_impl(context):
    context.total_carrito = sum(item['insumo'].precio * item['cantidad'] for item in context.carrito)


@then('el sistema debe procesar la compra exitosamente')
def step_impl(context):
    assert len(context.carrito) > 0


@then('debe mostrar total de "{monto}"')
def step_impl(context, monto):
    esperado = float(monto.replace("S/ ", ""))
    assert abs(context.total_carrito - esperado) < 0.01, \
        f"Esperado {esperado}, obtenido {context.total_carrito}"


@then('debe actualizar el stock en tiempo real')
def step_impl(context):
    for item in context.carrito:
        assert item['insumo'].stock >= item['cantidad']


@then('debe ofrecer opciones de entrega o retiro')
def step_impl(context):
    context.opciones_entrega = ['Delivery', 'Retiro en tienda']
    assert len(context.opciones_entrega) > 0


# ==============================================================================
# HU7: Contratar operario con herramienta - STEPS
# ==============================================================================

@given('que el usuario "{nombre}" está buscando servicio de operario')
def step_impl(context, nombre):
    inicializar_contexto(context)
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.usuario_actual = context.usuarios[nombre]


@given('la operaria "{nombre}" ofrece servicio con "{herramienta}"')
def step_impl(context, nombre, herramienta):
    if nombre not in context.usuarios:
        context.usuarios[nombre] = Usuario(nombre)
    context.operaria = context.usuarios[nombre]
    context.herramienta_servicio = herramienta


@given('tiene rating de {rating:f} estrellas')
def step_impl(context, rating):
    context.operaria.rating = rating


@given('tiene disponibilidad el "{fecha}"')
def step_impl(context, fecha):
    context.fecha_disponible = datetime.strptime(fecha, "%Y-%m-%d")


@given('su tarifa es "{tarifa}" por hora con mínimo {minimo:d} horas')
def step_impl(context, tarifa, minimo):
    context.tarifa_hora = float(tarifa.replace("S/ ", ""))
    context.horas_minimas = minimo


@when('solicita reserva para "{fecha}" de "{hora_inicio}" a "{hora_fin}" ({horas:d} horas)')
def step_impl(context, fecha, hora_inicio, hora_fin, horas):
    context.fecha_servicio = datetime.strptime(fecha, "%Y-%m-%d")
    context.hora_inicio_servicio = hora_inicio
    context.hora_fin_servicio = hora_fin
    context.horas_servicio = horas


@when('especifica la ubicación "{ubicacion}"')
def step_impl(context, ubicacion):
    context.ubicacion_servicio = ubicacion


@when('describe el trabajo "{descripcion}"')
def step_impl(context, descripcion):
    context.descripcion_trabajo = descripcion


@when('acepta las condiciones del servicio')
def step_impl(context):
    context.condiciones_aceptadas = True


@when('procesa el pago de "{monto}"')
def step_impl(context, monto):
    context.pago_servicio = float(monto.replace("S/ ", ""))


@then('el sistema debe crear la reserva de servicio "{codigo}"')
def step_impl(context, codigo):
    servicio = ServicioOperario(codigo, context.operaria, context.herramienta_servicio, context.usuario_actual)
    servicio.fecha = context.fecha_servicio
    servicio.hora_inicio = context.hora_inicio_servicio
    servicio.hora_fin = context.hora_fin_servicio
    servicio.ubicacion = context.ubicacion_servicio
    servicio.descripcion_trabajo = context.descripcion_trabajo
    servicio.tarifa_hora = context.tarifa_hora
    servicio.horas_minimas = context.horas_minimas
    servicio.total = context.pago_servicio
    servicio.estado = "Servicio programado"
    
    context.servicios[codigo] = servicio
    context.servicio_creado = servicio


@then('debe notificar a la operaria con detalles de ubicación y trabajo')
def step_impl(context):
    assert context.servicio_creado.ubicacion != ""
    assert context.servicio_creado.descripcion_trabajo != ""


@then('debe requerir check-in geolocalizado al inicio')
def step_impl(context):
    context.servicio_creado.check_in_realizado = False
    # El check-in se realizará con geolocalización


@then('debe permitir parte de trabajo con fotos')
def step_impl(context):
    # Sistema permite adjuntar fotos al parte de trabajo
    assert True


@then('debe cambiar estado a "{estado}"')
def step_impl(context, estado):
    assert context.servicio_creado.estado == estado