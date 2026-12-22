"""
Módulo de datos semilla para la plataforma Autotech 3D.

Proporciona la función seed_database() que puebla la base de datos
con datos realistas del dominio automotriz para desarrollo y demostración.
"""

from app.models import (
    Categoria,
    CompatibilidadPieza,
    GuiaReparacion,
    Marca,
    ModeloVehiculo,
    PasoGuia,
    Pieza,
    RelacionAcople,
    TipoMotor,
    TipoVehiculo,
    db,
)


def seed_database():
    """
    Puebla la base de datos con datos realistas de mecánica automotriz.

    Incluye 5 categorías, 15+ piezas, 3+ guías con pasos detallados
    y 10+ relaciones de ensamblaje entre piezas.
    Solo inserta datos si la tabla de categorías está vacía.
    """
    # Verificar si ya existen datos base para evitar duplicados
    if Categoria.query.first() is not None:
        print("La base de datos ya contiene datos base. Verificando vehículos...")
        seed_vehiculos()
        return

    # =========================================================================
    # Categorías principales del dominio automotriz
    # =========================================================================
    categorias_data = [
        {
            "nombre": "Motor",
            "descripcion": (
                "Componentes del motor de combustión interna, incluyendo "
                "el bloque, culata, sistema de distribución y lubricación."
            ),
            "icono": "fa-engine",
        },
        {
            "nombre": "Sistema Eléctrico",
            "descripcion": (
                "Componentes eléctricos y electrónicos del vehículo: "
                "alternador, batería, sistema de encendido y sensores."
            ),
            "icono": "fa-bolt",
        },
        {
            "nombre": "Frenos",
            "descripcion": (
                "Sistema de frenado del vehículo: discos, pastillas, "
                "cilindros, calipers y sistema ABS."
            ),
            "icono": "fa-circle-stop",
        },
        {
            "nombre": "Suspensión",
            "descripcion": (
                "Sistema de suspensión y dirección: amortiguadores, "
                "resortes, barras estabilizadoras y rótulas."
            ),
            "icono": "fa-road",
        },
        {
            "nombre": "Transmisión",
            "descripcion": (
                "Sistema de transmisión de potencia: caja de cambios, "
                "embrague, ejes, juntas homocinéticas y diferencial."
            ),
            "icono": "fa-gears",
        },
    ]

    categorias = {}
    for cat_data in categorias_data:
        categoria = Categoria(**cat_data)
        db.session.add(categoria)
        db.session.flush()  # Obtener el ID asignado
        categorias[cat_data["nombre"]] = categoria

    # =========================================================================
    # Piezas automotrices distribuidas en las categorías
    # =========================================================================
    piezas_data = [
        # --- Motor (4 piezas) ---
        {
            "nombre": "Pistón",
            "descripcion": (
                "Componente cilíndrico que se desplaza dentro del cilindro "
                "del motor, transmitiendo la fuerza de los gases de combustión "
                "al cigüeñal a través de la biela."
            ),
            "funcion": (
                "Convertir la presión de los gases de combustión en "
                "movimiento lineal alternativo."
            ),
            "categoria": "Motor",
            "imagen_url": "/static/img/piezas/piston.png",
            "modelo_3d_url": "/static/models/piston.glb",
        },
        {
            "nombre": "Cigüeñal",
            "descripcion": (
                "Eje principal del motor con manivelas que convierten el "
                "movimiento lineal de los pistones en movimiento rotativo "
                "para impulsar el vehículo."
            ),
            "funcion": (
                "Transformar el movimiento alternativo de los pistones "
                "en movimiento rotatorio continuo."
            ),
            "categoria": "Motor",
            "imagen_url": "/static/img/piezas/ciguenal.png",
            "modelo_3d_url": "/static/models/ciguenal.glb",
        },
        {
            "nombre": "Árbol de Levas",
            "descripcion": (
                "Eje con lóbulos excéntricos que controla la apertura y "
                "cierre de las válvulas de admisión y escape del motor "
                "sincronizado con el cigüeñal."
            ),
            "funcion": (
                "Controlar la temporización de las válvulas de admisión "
                "y escape del motor."
            ),
            "categoria": "Motor",
            "imagen_url": "/static/img/piezas/arbol_levas.png",
            "modelo_3d_url": "/static/models/arbol_levas.glb",
        },
        {
            "nombre": "Correa de Distribución",
            "descripcion": (
                "Banda dentada de caucho reforzado que sincroniza el "
                "movimiento del cigüeñal con el árbol de levas, "
                "asegurando la correcta apertura de válvulas."
            ),
            "funcion": (
                "Sincronizar la rotación del cigüeñal con el árbol "
                "de levas para mantener la distribución del motor."
            ),
            "categoria": "Motor",
            "imagen_url": "/static/img/piezas/correa_distribucion.png",
            "modelo_3d_url": "/static/models/correa_distribucion.glb",
        },
        # --- Sistema Eléctrico (3 piezas) ---
        {
            "nombre": "Alternador",
            "descripcion": (
                "Generador eléctrico accionado por el motor que produce "
                "corriente alterna, la rectifica y alimenta el sistema "
                "eléctrico del vehículo mientras recarga la batería."
            ),
            "funcion": (
                "Generar energía eléctrica para alimentar los sistemas "
                "del vehículo y recargar la batería."
            ),
            "categoria": "Sistema Eléctrico",
            "imagen_url": "/static/img/piezas/alternador.png",
            "modelo_3d_url": "/static/models/alternador.glb",
        },
        {
            "nombre": "Bujía de Encendido",
            "descripcion": (
                "Dispositivo que genera la chispa eléctrica necesaria para "
                "inflamar la mezcla aire-combustible dentro de la cámara "
                "de combustión del motor."
            ),
            "funcion": (
                "Producir la chispa de alta tensión que inicia la "
                "combustión en el cilindro del motor."
            ),
            "categoria": "Sistema Eléctrico",
            "imagen_url": "/static/img/piezas/bujia.png",
            "modelo_3d_url": "/static/models/bujia.glb",
        },
        {
            "nombre": "Batería",
            "descripcion": (
                "Acumulador de energía eléctrica de 12V que almacena "
                "la carga necesaria para el arranque del motor y alimenta "
                "los sistemas eléctricos cuando el motor está apagado."
            ),
            "funcion": (
                "Almacenar y suministrar energía eléctrica para el "
                "arranque y los sistemas auxiliares del vehículo."
            ),
            "categoria": "Sistema Eléctrico",
            "imagen_url": "/static/img/piezas/bateria.png",
            "modelo_3d_url": "/static/models/bateria.glb",
        },
        # --- Frenos (3 piezas) ---
        {
            "nombre": "Disco de Freno",
            "descripcion": (
                "Disco metálico ventilado montado en el buje de la rueda "
                "que gira solidariamente con ella. Las pastillas presionan "
                "contra él para generar la fuerza de frenado por fricción."
            ),
            "funcion": (
                "Proporcionar la superficie de fricción donde las "
                "pastillas actúan para detener la rueda."
            ),
            "categoria": "Frenos",
            "imagen_url": "/static/img/piezas/disco_freno.png",
            "modelo_3d_url": "/static/models/disco_freno.glb",
        },
        {
            "nombre": "Pastilla de Freno",
            "descripcion": (
                "Elemento de fricción compuesto por un soporte metálico "
                "y un material de alta resistencia térmica que se presiona "
                "contra el disco de freno para detener el vehículo."
            ),
            "funcion": (
                "Generar la fricción necesaria contra el disco de freno "
                "para reducir la velocidad del vehículo."
            ),
            "categoria": "Frenos",
            "imagen_url": "/static/img/piezas/pastilla_freno.png",
            "modelo_3d_url": "/static/models/pastilla_freno.glb",
        },
        {
            "nombre": "Caliper de Freno",
            "descripcion": (
                "Mordaza hidráulica que aloja las pastillas de freno y, "
                "al recibir presión del líquido de frenos, las empuja "
                "contra el disco para generar el frenado."
            ),
            "funcion": (
                "Alojar las pastillas y aplicar la presión hidráulica "
                "necesaria para comprimir las pastillas contra el disco."
            ),
            "categoria": "Frenos",
            "imagen_url": "/static/img/piezas/caliper.png",
            "modelo_3d_url": "/static/models/caliper.glb",
        },
        # --- Suspensión (3 piezas) ---
        {
            "nombre": "Amortiguador",
            "descripcion": (
                "Dispositivo hidráulico o de gas que absorbe y disipa "
                "la energía de las oscilaciones del resorte, controlando "
                "el movimiento de la suspensión y manteniendo el contacto "
                "del neumático con el suelo."
            ),
            "funcion": (
                "Amortiguar las oscilaciones de la suspensión para "
                "mantener estabilidad y confort de marcha."
            ),
            "categoria": "Suspensión",
            "imagen_url": "/static/img/piezas/amortiguador.png",
            "modelo_3d_url": "/static/models/amortiguador.glb",
        },
        {
            "nombre": "Resorte Helicoidal",
            "descripcion": (
                "Muelle de acero en forma de espiral que absorbe los "
                "impactos de las irregularidades del camino y soporta "
                "el peso del vehículo sobre las ruedas."
            ),
            "funcion": (
                "Absorber los impactos del terreno y soportar el peso "
                "del vehículo manteniendo la altura de la carrocería."
            ),
            "categoria": "Suspensión",
            "imagen_url": "/static/img/piezas/resorte.png",
            "modelo_3d_url": "/static/models/resorte.glb",
        },
        {
            "nombre": "Rótula de Suspensión",
            "descripcion": (
                "Articulación esférica que conecta los brazos de control "
                "con la mangueta de la rueda, permitiendo el movimiento "
                "vertical de la suspensión y el giro de la dirección."
            ),
            "funcion": (
                "Permitir la articulación entre los brazos de control "
                "y la mangueta para el movimiento de la suspensión."
            ),
            "categoria": "Suspensión",
            "imagen_url": "/static/img/piezas/rotula.png",
            "modelo_3d_url": "/static/models/rotula.glb",
        },
        # --- Transmisión (2 piezas) ---
        {
            "nombre": "Disco de Embrague",
            "descripcion": (
                "Disco de fricción que se acopla entre el volante del "
                "motor y la caja de cambios, permitiendo transmitir o "
                "interrumpir el par motor de forma suave y progresiva."
            ),
            "funcion": (
                "Transmitir o interrumpir el par motor hacia la caja "
                "de cambios permitiendo los cambios de marcha."
            ),
            "categoria": "Transmisión",
            "imagen_url": "/static/img/piezas/disco_embrague.png",
            "modelo_3d_url": "/static/models/disco_embrague.glb",
        },
        {
            "nombre": "Junta Homocinética",
            "descripcion": (
                "Articulación de velocidad constante que transmite el "
                "par motor desde la caja de cambios a las ruedas, "
                "permitiendo el movimiento de la suspensión y la dirección "
                "sin variaciones en la velocidad de giro."
            ),
            "funcion": (
                "Transmitir el par motor a las ruedas motrices "
                "manteniendo velocidad angular constante en cualquier "
                "ángulo de giro."
            ),
            "categoria": "Transmisión",
            "imagen_url": "/static/img/piezas/junta_homocinetica.png",
            "modelo_3d_url": "/static/models/junta_homocinetica.glb",
        },
    ]

    piezas = {}
    for pieza_data in piezas_data:
        categoria_nombre = pieza_data.pop("categoria")
        pieza = Pieza(
            categoria_id=categorias[categoria_nombre].id,
            **pieza_data,
        )
        db.session.add(pieza)
        db.session.flush()
        piezas[pieza.nombre] = pieza

    # =========================================================================
    # Guías de reparación con pasos detallados
    # =========================================================================
    guias_pasos = [
        {
            "guia": {
                "titulo": "Cambio de Pastillas de Freno Delanteras",
                "descripcion": (
                    "Procedimiento completo para reemplazar las pastillas "
                    "de freno delanteras en un vehículo de turismo. "
                    "Incluye inspección del disco y sangrado del sistema."
                ),
                "dificultad": "medio",
                "tiempo_estimado": "1 hora 30 minutos",
                "pieza": "Pastilla de Freno",
            },
            "pasos": [
                {
                    "numero_paso": 1,
                    "titulo": "Preparación y seguridad",
                    "instruccion": (
                        "Estacione el vehículo en superficie plana y firme. "
                        "Coloque el freno de mano y calzas en las ruedas "
                        "traseras. Afloje los tornillos de la rueda delantera "
                        "antes de elevar el vehículo con el gato hidráulico."
                    ),
                    "imagen_url": "/static/img/guias/frenos_paso1.png",
                    "advertencia": (
                        "Nunca trabaje bajo un vehículo sostenido únicamente "
                        "por el gato. Use siempre caballetes de seguridad."
                    ),
                },
                {
                    "numero_paso": 2,
                    "titulo": "Desmontaje del caliper",
                    "instruccion": (
                        "Retire la rueda. Localice los tornillos guía del "
                        "caliper (generalmente 2 tornillos Allen o Torx). "
                        "Desatornille y retire el caliper con cuidado. "
                        "Sujételo con un alambre al resorte de la suspensión "
                        "sin desconectar la manguera de freno."
                    ),
                    "imagen_url": "/static/img/guias/frenos_paso2.png",
                    "advertencia": (
                        "No deje el caliper colgando de la manguera de freno, "
                        "podría dañarla y causar una pérdida de líquido."
                    ),
                },
                {
                    "numero_paso": 3,
                    "titulo": "Inspección del disco de freno",
                    "instruccion": (
                        "Con el caliper retirado, inspeccione el disco de "
                        "freno. Mida el espesor con un micrómetro y compárelo "
                        "con la especificación mínima del fabricante. Verifique "
                        "que no haya grietas, surcos profundos ni deformaciones."
                    ),
                    "imagen_url": "/static/img/guias/frenos_paso3.png",
                    "advertencia": None,
                },
                {
                    "numero_paso": 4,
                    "titulo": "Instalación de las pastillas nuevas",
                    "instruccion": (
                        "Retire las pastillas usadas. Limpie el soporte del "
                        "caliper con un cepillo metálico. Aplique grasa "
                        "cerámica en las guías. Comprima el pistón del caliper "
                        "con una herramienta adecuada. Instale las pastillas "
                        "nuevas asegurándose de su correcta orientación."
                    ),
                    "imagen_url": "/static/img/guias/frenos_paso4.png",
                    "advertencia": (
                        "Al comprimir el pistón, abra el tapón del depósito "
                        "de líquido de frenos para evitar sobrepresión."
                    ),
                },
                {
                    "numero_paso": 5,
                    "titulo": "Montaje final y verificación",
                    "instruccion": (
                        "Reinstale el caliper y apriete los tornillos guía "
                        "al par especificado. Monte la rueda y apriete los "
                        "tornillos en estrella. Baje el vehículo. Pise el "
                        "pedal de freno varias veces para asentar las pastillas. "
                        "Verifique el nivel de líquido de frenos."
                    ),
                    "imagen_url": "/static/img/guias/frenos_paso5.png",
                    "advertencia": (
                        "Antes de circular, verifique que el pedal de freno "
                        "esté firme. Realice las primeras frenadas suaves "
                        "para asentar las pastillas nuevas."
                    ),
                },
            ],
        },
        {
            "guia": {
                "titulo": "Reemplazo del Alternador",
                "descripcion": (
                    "Guía paso a paso para diagnosticar y reemplazar el "
                    "alternador del vehículo cuando presenta fallas de "
                    "carga o ruidos anormales."
                ),
                "dificultad": "dificil",
                "tiempo_estimado": "2 horas",
                "pieza": "Alternador",
            },
            "pasos": [
                {
                    "numero_paso": 1,
                    "titulo": "Desconexión de la batería",
                    "instruccion": (
                        "Apague el motor y retire la llave. Desconecte "
                        "el terminal negativo (-) de la batería primero, "
                        "luego el positivo (+). Espere 5 minutos antes "
                        "de continuar."
                    ),
                    "imagen_url": "/static/img/guias/alternador_paso1.png",
                    "advertencia": (
                        "Siempre desconecte primero el terminal negativo "
                        "para evitar cortocircuitos. Use guantes aislantes."
                    ),
                },
                {
                    "numero_paso": 2,
                    "titulo": "Retiro de la correa de accesorios",
                    "instruccion": (
                        "Localice el tensor automático de la correa. "
                        "Con una llave o herramienta tensora, alivie la "
                        "tensión y deslice la correa fuera de la polea "
                        "del alternador. Anote el recorrido de la correa "
                        "o tome una foto antes de retirarla."
                    ),
                    "imagen_url": "/static/img/guias/alternador_paso2.png",
                    "advertencia": None,
                },
                {
                    "numero_paso": 3,
                    "titulo": "Desmontaje del alternador",
                    "instruccion": (
                        "Desconecte los cables eléctricos del alternador: "
                        "el conector de señal y el cable principal (tuerca). "
                        "Retire los tornillos de fijación (generalmente 2-3). "
                        "Extraiga el alternador del motor."
                    ),
                    "imagen_url": "/static/img/guias/alternador_paso3.png",
                    "advertencia": (
                        "El alternador puede pesar entre 5 y 8 kg. "
                        "Sujételo con firmeza al retirar el último tornillo."
                    ),
                },
                {
                    "numero_paso": 4,
                    "titulo": "Instalación y prueba",
                    "instruccion": (
                        "Monte el alternador nuevo en posición. Apriete los "
                        "tornillos de fijación al par especificado. Reconecte "
                        "los cables eléctricos. Instale la correa. Reconecte "
                        "la batería (positivo primero, luego negativo). "
                        "Arranque el motor y verifique con un multímetro que "
                        "el voltaje de carga esté entre 13.5V y 14.5V."
                    ),
                    "imagen_url": "/static/img/guias/alternador_paso4.png",
                    "advertencia": (
                        "Si el voltaje de carga no es correcto, verifique "
                        "las conexiones antes de asumir un defecto del "
                        "alternador nuevo."
                    ),
                },
            ],
        },
        {
            "guia": {
                "titulo": "Sustitución de Amortiguadores Delanteros",
                "descripcion": (
                    "Procedimiento para reemplazar los amortiguadores "
                    "delanteros tipo McPherson, incluyendo la compresión "
                    "segura del resorte y el montaje del conjunto."
                ),
                "dificultad": "dificil",
                "tiempo_estimado": "3 horas",
                "pieza": "Amortiguador",
            },
            "pasos": [
                {
                    "numero_paso": 1,
                    "titulo": "Elevación y desmontaje de la rueda",
                    "instruccion": (
                        "Afloje las tuercas de la rueda con el vehículo "
                        "en el suelo. Eleve el vehículo y colóquelo sobre "
                        "caballetes. Retire la rueda. Localice la torre "
                        "del amortiguador en el compartimento del motor "
                        "(3 tuercas superiores)."
                    ),
                    "imagen_url": "/static/img/guias/amortiguador_paso1.png",
                    "advertencia": (
                        "El conjunto resorte-amortiguador está bajo gran "
                        "tensión. Use siempre compresores de resortes "
                        "homologados."
                    ),
                },
                {
                    "numero_paso": 2,
                    "titulo": "Desconexión de componentes",
                    "instruccion": (
                        "Desconecte el sensor ABS si está presente. "
                        "Retire el tornillo que une el amortiguador a la "
                        "mangueta. Desconecte la bieleta de la barra "
                        "estabilizadora. Retire las 3 tuercas superiores "
                        "de la torre."
                    ),
                    "imagen_url": "/static/img/guias/amortiguador_paso2.png",
                    "advertencia": (
                        "No retire la tuerca central superior del vástago "
                        "del amortiguador sin comprimir el resorte primero."
                    ),
                },
                {
                    "numero_paso": 3,
                    "titulo": "Compresión del resorte y cambio",
                    "instruccion": (
                        "Con el conjunto fuera del vehículo, instale los "
                        "compresores de resorte y comprima el muelle hasta "
                        "que quede libre la tuerca superior. Retire la tuerca "
                        "del vástago, el plato superior y el resorte. Monte "
                        "todo sobre el amortiguador nuevo en orden inverso."
                    ),
                    "imagen_url": "/static/img/guias/amortiguador_paso3.png",
                    "advertencia": (
                        "PELIGRO: Un resorte comprimido almacena energía "
                        "suficiente para causar lesiones graves. Verifique "
                        "que los compresores estén bien sujetos."
                    ),
                },
                {
                    "numero_paso": 4,
                    "titulo": "Montaje e instalación final",
                    "instruccion": (
                        "Instale el conjunto en el vehículo. Apriete las "
                        "tuercas de la torre al par especificado. Conecte "
                        "la mangueta, la bieleta estabilizadora y el sensor "
                        "ABS. Monte la rueda. Baje el vehículo y apriete "
                        "todo al par final con el peso sobre las ruedas."
                    ),
                    "imagen_url": "/static/img/guias/amortiguador_paso4.png",
                    "advertencia": (
                        "Después del reemplazo es obligatorio realizar una "
                        "alineación de dirección en un taller especializado."
                    ),
                },
            ],
        },
    ]

    for guia_pasos in guias_pasos:
        guia_data = guia_pasos["guia"]
        pieza_nombre = guia_data.pop("pieza")
        guia = GuiaReparacion(
            pieza_id=piezas[pieza_nombre].id,
            **guia_data,
        )
        db.session.add(guia)
        db.session.flush()

        for paso_data in guia_pasos["pasos"]:
            paso = PasoGuia(guia_id=guia.id, **paso_data)
            db.session.add(paso)

    # =========================================================================
    # Relaciones de acople entre piezas (ensamblaje automotriz)
    # =========================================================================
    relaciones_data = [
        {
            "origen": "Pistón",
            "destino": "Cigüeñal",
            "tipo": "conecta_con",
            "descripcion": (
                "El pistón se conecta al cigüeñal a través de la biela, "
                "transmitiendo la fuerza de combustión."
            ),
        },
        {
            "origen": "Cigüeñal",
            "destino": "Correa de Distribución",
            "tipo": "conecta_con",
            "descripcion": (
                "El cigüeñal acciona la correa de distribución a través "
                "de su polea dentada delantera."
            ),
        },
        {
            "origen": "Correa de Distribución",
            "destino": "Árbol de Levas",
            "tipo": "conecta_con",
            "descripcion": (
                "La correa de distribución sincroniza la rotación del "
                "árbol de levas con el cigüeñal."
            ),
        },
        {
            "origen": "Alternador",
            "destino": "Batería",
            "tipo": "conecta_con",
            "descripcion": (
                "El alternador recarga la batería mientras el motor "
                "está en funcionamiento."
            ),
        },
        {
            "origen": "Bujía de Encendido",
            "destino": "Pistón",
            "tipo": "se_ensambla_en",
            "descripcion": (
                "La bujía se instala en la culata, justo encima de la "
                "cámara de combustión donde se desplaza el pistón."
            ),
        },
        {
            "origen": "Pastilla de Freno",
            "destino": "Caliper de Freno",
            "tipo": "se_ensambla_en",
            "descripcion": (
                "Las pastillas de freno se alojan dentro del caliper, "
                "siendo presionadas por el pistón hidráulico."
            ),
        },
        {
            "origen": "Caliper de Freno",
            "destino": "Disco de Freno",
            "tipo": "se_ensambla_en",
            "descripcion": (
                "El caliper se monta sobre el disco de freno, "
                "envolviendo una sección del mismo."
            ),
        },
        {
            "origen": "Amortiguador",
            "destino": "Resorte Helicoidal",
            "tipo": "se_ensambla_en",
            "descripcion": (
                "El resorte helicoidal se monta alrededor del "
                "amortiguador en el conjunto McPherson."
            ),
        },
        {
            "origen": "Rótula de Suspensión",
            "destino": "Amortiguador",
            "tipo": "conecta_con",
            "descripcion": (
                "La rótula conecta el brazo de control inferior "
                "con la mangueta que sostiene el conjunto "
                "amortiguador-resorte."
            ),
        },
        {
            "origen": "Disco de Embrague",
            "destino": "Cigüeñal",
            "tipo": "conecta_con",
            "descripcion": (
                "El disco de embrague se acopla al volante de inercia "
                "solidario al cigüeñal para transmitir el par motor."
            ),
        },
        {
            "origen": "Junta Homocinética",
            "destino": "Disco de Embrague",
            "tipo": "requiere",
            "descripcion": (
                "La junta homocinética requiere que el embrague "
                "transmita el par desde el motor para llevar la "
                "potencia a las ruedas."
            ),
        },
        {
            "origen": "Batería",
            "destino": "Bujía de Encendido",
            "tipo": "requiere",
            "descripcion": (
                "La batería suministra la energía eléctrica inicial "
                "que la bobina transforma para generar la chispa "
                "en la bujía."
            ),
        },
    ]

    for rel_data in relaciones_data:
        relacion = RelacionAcople(
            pieza_origen_id=piezas[rel_data["origen"]].id,
            pieza_destino_id=piezas[rel_data["destino"]].id,
            tipo_relacion=rel_data["tipo"],
            descripcion=rel_data["descripcion"],
        )
        db.session.add(relacion)

    # Confirmar todos los cambios en la base de datos
    db.session.commit()
    print("Base de datos poblada exitosamente con datos de semilla.")
    seed_vehiculos()


def _get_or_create(model, lookup, defaults=None):
    """Obtiene un registro existente o lo inserta, completando campos vacíos."""
    instance = model.query.filter_by(**lookup).first()
    if instance is not None:
        if defaults:
            for key, val in defaults.items():
                if getattr(instance, key, None) is None and val is not None:
                    setattr(instance, key, val)
        return instance
    params = {**lookup, **(defaults or {})}
    instance = model(**params)
    db.session.add(instance)
    db.session.flush()
    return instance


def seed_vehiculos():
    """Puebla marcas, tipos de vehículo, tipos de motor, modelos y compatibilidad."""
    marcas_data = [
        {"nombre": "Renault", "pais_origen": "Francia"},
        {"nombre": "Volkswagen", "pais_origen": "Alemania"},
        {"nombre": "Toyota", "pais_origen": "Japón"},
        {"nombre": "Chevrolet", "pais_origen": "Estados Unidos"},
        {"nombre": "Ford", "pais_origen": "Estados Unidos"},
        {"nombre": "Mercedes-Benz", "pais_origen": "Alemania"},
        {"nombre": "Volvo", "pais_origen": "Suecia"},
        {"nombre": "Kenworth", "pais_origen": "Estados Unidos"},
    ]
    marcas = {}
    for item in marcas_data:
        marca = _get_or_create(
            Marca,
            {"nombre": item["nombre"]},
            {"pais_origen": item["pais_origen"]},
        )
        marcas[marca.nombre] = marca

    tipos_vehiculo_data = [
        {
            "nombre": "Auto Familiar",
            "slug": "familiar",
            "descripcion": (
                "Automóvil práctico de uso familiar o hatchback urbano de concesionario."
            ),
            "ejes_tipicos": 2,
            "icono": "fa-car-side",
        },
        {
            "nombre": "Auto Deportivo",
            "slug": "deportivo",
            "descripcion": (
                "Automóvil coupé o compacto deportivo de alto desempeño y aerodinámica."
            ),
            "ejes_tipicos": 2,
            "icono": "fa-gauge-high",
        },
        {
            "nombre": "Coche / Sedán",
            "slug": "coche",
            "descripcion": "Automóvil ligero de pasajeros con carrocería monocasco.",
            "ejes_tipicos": 2,
            "icono": "fa-car",
        },
        {
            "nombre": "Camioneta / Pickup",
            "slug": "camioneta",
            "descripcion": "Vehículo utilitario con platón de carga y chasis reforzado.",
            "ejes_tipicos": 2,
            "icono": "fa-truck-pickup",
        },
        {
            "nombre": "SUV / Todoterreno",
            "slug": "suv",
            "descripcion": "Vehículo utilitario deportivo de tracción delantera o integral.",
            "ejes_tipicos": 2,
            "icono": "fa-car-side",
        },
        {
            "nombre": "Bus Urbano e Intermunicipal",
            "slug": "bus",
            "descripcion": (
                "Transporte colectivo de pasajeros de chasis largo y alto par."
            ),
            "ejes_tipicos": 2,
            "icono": "fa-bus",
        },
        {
            "nombre": "Tráiler / Tractocamión",
            "slug": "trailer",
            "descripcion": (
                "Vehículo pesado de carga larga distancia y arrastre de semirremolque."
            ),
            "ejes_tipicos": 5,
            "icono": "fa-truck-moving",
        },
        {
            "nombre": "Motocicleta",
            "slug": "moto",
            "descripcion": "Vehículo de dos ruedas de alta relación potencia-peso.",
            "ejes_tipicos": 2,
            "icono": "fa-motorcycle",
        },
    ]
    tipos_vehiculo = {}
    for item in tipos_vehiculo_data:
        tv = _get_or_create(
            TipoVehiculo,
            {"slug": item["slug"]},
            {
                "nombre": item["nombre"],
                "descripcion": item["descripcion"],
                "ejes_tipicos": item["ejes_tipicos"],
                "icono": item["icono"],
            },
        )
        tipos_vehiculo[tv.slug] = tv

    tipos_motor_data = [
        {
            "nombre": "Carburador 4 Cilindros (1.3L Clásico)",
            "codigo": "carburador-l4",
            "combustible": "Gasolina",
            "arquitectura": "4 cilindros en línea OHV a carburador",
            "cilindrada_tipica": "1.1L - 1.4L",
            "descripcion": (
                "Motor clásico de 4 pistones aspirado con carburador y "
                "distribuidor mecánico."
            ),
        },
        {
            "nombre": "Gasolina 4 Cilindros en Línea",
            "codigo": "gasolina-l4",
            "combustible": "Gasolina",
            "arquitectura": "4 cilindros en línea DOHC",
            "cilindrada_tipica": "1.0L - 2.0L",
            "descripcion": (
                "Motor de encendido por chispa compacto y eficiente para coches urbanos."
            ),
        },
        {
            "nombre": "Diésel Turboalimentado",
            "codigo": "diesel-turbo",
            "combustible": "Diésel",
            "arquitectura": "4 cilindros en línea Turbo Intercooler",
            "cilindrada_tipica": "2.4L - 3.0L",
            "descripcion": (
                "Motor de encendido por compresión con alto torque en bajas RPM para pickups."
            ),
        },
        {
            "nombre": "Diésel Heavy-Duty 6 en Línea",
            "codigo": "diesel-heavy",
            "combustible": "Diésel",
            "arquitectura": "6 cilindros en línea Turbo VGT",
            "cilindrada_tipica": "11.0L - 16.1L",
            "descripcion": (
                "Propulsor industrial de servicio pesado con freno motor para buses y tráileres."
            ),
        },
        {
            "nombre": "Híbrido (HEV)",
            "codigo": "hibrido",
            "combustible": "Híbrido",
            "arquitectura": "Ciclo Atkinson + Motor Síncrono",
            "cilindrada_tipica": "1.8L - 2.5L",
            "descripcion": (
                "Tren motriz combinado térmico-eléctrico con frenado regenerativo."
            ),
        },
        {
            "nombre": "V6 / V8 Gasolina",
            "codigo": "gasolina-v6-v8",
            "combustible": "Gasolina",
            "arquitectura": "V6 / V8 DOHC Inyección Directa",
            "cilindrada_tipica": "3.5L - 5.0L",
            "descripcion": (
                "Configuración en V de alto desempeño y capacidad de remolque."
            ),
        },
        {
            "nombre": "Eléctrico (BEV)",
            "codigo": "electrico",
            "combustible": "Eléctrico",
            "arquitectura": "Motor Síncrono de Imanes Permanentes",
            "cilindrada_tipica": "0 cc (Batería HV)",
            "descripcion": (
                "Propulsión 100% eléctrica de par instantáneo sin combustión interna."
            ),
        },
    ]
    tipos_motor = {}
    for item in tipos_motor_data:
        tm = _get_or_create(
            TipoMotor,
            {"codigo": item["codigo"]},
            {
                "nombre": item["nombre"],
                "combustible": item["combustible"],
                "arquitectura": item["arquitectura"],
                "cilindrada_tipica": item["cilindrada_tipica"],
                "descripcion": item["descripcion"],
            },
        )
        tipos_motor[tm.codigo] = tm

    modelos_data = [
        {
            "nombre": "Renault 4 GTL (Clásico)",
            "anio_inicio": 1978,
            "anio_fin": 1992,
            "marca": "Renault",
            "tipo_vehiculo": "familiar",
            "tipo_motor": "carburador-l4",
            "cilindraje": "1.300 cc",
            "potencia_hp": 45,
            "torque_nm": 90,
            "alimentacion": "Carburador Solex 32",
            "epoca": "clasico",
            "preset_3d": "renault4",
            "color_fabrica": "#90bede",
            "descripcion": (
                "Icónico familiar clásico azul cielo con motor 4 cilindros de "
                "1.300 cc a carburador, fácil mantenimiento y gran altura libre."
            ),
        },
        {
            "nombre": "New Beetle Turbo",
            "anio_inicio": 2012,
            "anio_fin": 2019,
            "marca": "Volkswagen",
            "tipo_vehiculo": "deportivo",
            "tipo_motor": "gasolina-l4",
            "cilindraje": "2.0L TSI",
            "potencia_hp": 200,
            "torque_nm": 280,
            "alimentacion": "Inyección Directa Turbo TSI",
            "epoca": "moderno",
            "preset_3d": "beetle",
            "color_fabrica": "#f1f5f9",
            "descripcion": (
                "Coupé compacto moderno de silueta curva emblemática, arcos "
                "pronunciados, faros bi-xenón redondos y motor 4 cilindros turbo."
            ),
        },
        {
            "nombre": "Corolla",
            "anio_inicio": 2020,
            "anio_fin": 2026,
            "marca": "Toyota",
            "tipo_vehiculo": "familiar",
            "tipo_motor": "gasolina-l4",
            "cilindraje": "1.8L",
            "potencia_hp": 138,
            "torque_nm": 173,
            "alimentacion": "Inyección Electrónica Multipunto",
            "epoca": "moderno",
            "preset_3d": "familiar",
            "color_fabrica": "#94a3b8",
            "descripcion": (
                "Sedán familiar moderno con motor 4 en línea de distribución DOHC."
            ),
        },
        {
            "nombre": "Corolla Hybrid",
            "anio_inicio": 2021,
            "anio_fin": 2026,
            "marca": "Toyota",
            "tipo_vehiculo": "coche",
            "tipo_motor": "hibrido",
            "cilindraje": "1.8L HEV",
            "potencia_hp": 122,
            "torque_nm": 142,
            "alimentacion": "Inyección Híbrida Atkinson",
            "epoca": "moderno",
            "preset_3d": "familiar",
            "color_fabrica": "#1d4ed8",
            "descripcion": (
                "Sedán híbrido autorrecargable con motor térmico Atkinson e inversor."
            ),
        },
        {
            "nombre": "Hilux",
            "anio_inicio": 2018,
            "anio_fin": 2026,
            "marca": "Toyota",
            "tipo_vehiculo": "camioneta",
            "tipo_motor": "diesel-turbo",
            "cilindraje": "2.8L Turbo",
            "potencia_hp": 201,
            "torque_nm": 500,
            "alimentacion": "Common Rail Turbodiésel",
            "epoca": "moderno",
            "preset_3d": "camioneta",
            "color_fabrica": "#c81e1e",
            "descripcion": (
                "Pickup de trabajo pesado 4x4 con chasis de largueros y motor turbodiésel."
            ),
        },
        {
            "nombre": "Onix Turbo",
            "anio_inicio": 2020,
            "anio_fin": 2026,
            "marca": "Chevrolet",
            "tipo_vehiculo": "coche",
            "tipo_motor": "gasolina-l4",
            "cilindraje": "1.0L Turbo",
            "potencia_hp": 116,
            "torque_nm": 160,
            "alimentacion": "Inyección Directa Turbo",
            "epoca": "moderno",
            "preset_3d": "deportivo",
            "color_fabrica": "#ea580c",
            "descripcion": (
                "Sedán urbano turboalimentado con encendido electrónico independiente."
            ),
        },
        {
            "nombre": "Blazer EV",
            "anio_inicio": 2024,
            "anio_fin": 2026,
            "marca": "Chevrolet",
            "tipo_vehiculo": "suv",
            "tipo_motor": "electrico",
            "cilindraje": "Dual Motor AWD",
            "potencia_hp": 340,
            "torque_nm": 440,
            "alimentacion": "Inversor Eléctrico 400V",
            "epoca": "moderno",
            "preset_3d": "suv",
            "color_fabrica": "#2563eb",
            "descripcion": "SUV eléctrico sobre plataforma Ultium con frenado regenerativo.",
        },
        {
            "nombre": "F-150",
            "anio_inicio": 2021,
            "anio_fin": 2026,
            "marca": "Ford",
            "tipo_vehiculo": "camioneta",
            "tipo_motor": "gasolina-v6-v8",
            "cilindraje": "3.5L EcoBoost V6",
            "potencia_hp": 400,
            "torque_nm": 678,
            "alimentacion": "Inyección Directa Biturbo",
            "epoca": "moderno",
            "preset_3d": "camioneta",
            "color_fabrica": "#111827",
            "descripcion": "Pickup full-size biturbo de alta capacidad de carga y arrastre.",
        },
        {
            "nombre": "O 500 RS",
            "anio_inicio": 2019,
            "anio_fin": 2026,
            "marca": "Mercedes-Benz",
            "tipo_vehiculo": "bus",
            "tipo_motor": "diesel-heavy",
            "cilindraje": "12.0L OM 457",
            "potencia_hp": 354,
            "torque_nm": 1600,
            "alimentacion": "Inyección Electrónica Unidad-Bomba",
            "epoca": "moderno",
            "preset_3d": "bus",
            "color_fabrica": "#e2e8f0",
            "descripcion": (
                "Chasis para autobús intermunicipal con suspensión neumática y freno de servicio."
            ),
        },
        {
            "nombre": "T680",
            "anio_inicio": 2020,
            "anio_fin": 2026,
            "marca": "Kenworth",
            "tipo_vehiculo": "trailer",
            "tipo_motor": "diesel-heavy",
            "cilindraje": "12.9L PACCAR MX-13",
            "potencia_hp": 455,
            "torque_nm": 2240,
            "alimentacion": "Common Rail Alta Presión",
            "epoca": "moderno",
            "preset_3d": "trailer",
            "color_fabrica": "#c81e1e",
            "descripcion": (
                "Tractocamión aerodinámico clase 8 para transporte de carga pesada."
            ),
        },
        {
            "nombre": "FH16",
            "anio_inicio": 2020,
            "anio_fin": 2026,
            "marca": "Volvo",
            "tipo_vehiculo": "trailer",
            "tipo_motor": "diesel-heavy",
            "cilindraje": "16.1L D16K",
            "potencia_hp": 750,
            "torque_nm": 3550,
            "alimentacion": "Common Rail Heavy-Duty",
            "epoca": "moderno",
            "preset_3d": "trailer",
            "color_fabrica": "#1d4ed8",
            "descripcion": (
                "Tractocamión de ultra alto torque con tren motriz I-Shift reforzado."
            ),
        },
    ]

    modelos = {}
    for item in modelos_data:
        modelo = _get_or_create(
            ModeloVehiculo,
            {
                "marca_id": marcas[item["marca"]].id,
                "nombre": item["nombre"],
                "tipo_motor_id": tipos_motor[item["tipo_motor"]].id,
            },
            {
                "anio_inicio": item["anio_inicio"],
                "anio_fin": item["anio_fin"],
                "tipo_vehiculo_id": tipos_vehiculo[item["tipo_vehiculo"]].id,
                "cilindraje": item["cilindraje"],
                "potencia_hp": item["potencia_hp"],
                "torque_nm": item["torque_nm"],
                "alimentacion": item.get("alimentacion"),
                "epoca": item.get("epoca"),
                "preset_3d": item.get("preset_3d"),
                "color_fabrica": item.get("color_fabrica"),
                "descripcion": item["descripcion"],
            },
        )
        modelos[modelo.nombre] = modelo

    piezas_por_nombre = {p.nombre: p for p in Pieza.query.all()}
    compatibilidades_data = [
        ("Pistón", "Renault 4 GTL (Clásico)", "Bloque 1.3L", "Pistón 73 mm 9.5:1"),
        (
            "Bujía de Encendido",
            "Renault 4 GTL (Clásico)",
            "Culata OHV",
            "Bujía rosca corta encendido por platino",
        ),
        (
            "Alternador",
            "Renault 4 GTL (Clásico)",
            "Soporte lateral",
            "Alternador clásico 12V 50A",
        ),
        (
            "Amortiguador",
            "Renault 4 GTL (Clásico)",
            "Barras de torsión",
            "Amortiguador hidráulico largo recorrido",
        ),
        (
            "Pistón",
            "New Beetle Turbo",
            "Bloque 2.0 TSI",
            "Pistón forjado baja fricción",
        ),
        (
            "Bujía de Encendido",
            "New Beetle Turbo",
            "Culata DOHC",
            "Bujía de iridio alta temperatura",
        ),
        (
            "Disco de Freno",
            "New Beetle Turbo",
            "Eje delantero",
            "Disco ventilado 312 mm",
        ),
        (
            "Correa de Distribución",
            "New Beetle Turbo",
            "Distribución",
            "Kit sincronización DOHC",
        ),
        ("Pistón", "Corolla", "Cámara de combustión", "Pistón ligero 80.5 mm"),
        (
            "Bujía de Encendido",
            "Corolla",
            "Culata",
            "Bujía de iridio grado térmico medio",
        ),
        ("Alternador", "Corolla", "Frontal motor", "Alternador 12V 110A"),
        ("Disco de Freno", "Corolla", "Eje delantero", "Disco ventilado 280 mm"),
        ("Amortiguador", "Corolla", "Suspensión delantera", "Puntal MacPherson"),
        (
            "Bujía de Encendido",
            "Corolla Hybrid",
            "Culata",
            "Encendido de alta eficiencia",
        ),
        (
            "Pastilla de Freno",
            "Corolla Hybrid",
            "Caliper delantero",
            "Compuesto de bajo desgaste",
        ),
        ("Pistón", "Hilux", "Bloque diésel", "Pistón reforzado cámara toroidal"),
        ("Alternador", "Hilux", "Accesorio derecho", "Alternador 12V 130A"),
        ("Amortiguador", "Hilux", "Eje delantero", "Amortiguador bitubo reforzado"),
        (
            "Bujía de Encendido",
            "Onix Turbo",
            "Culata",
            "Electrodo de iridio para sobrepresión",
        ),
        (
            "Correa de Distribución",
            "Onix Turbo",
            "Distribución",
            "Correa bañada en aceite",
        ),
        (
            "Disco de Freno",
            "Blazer EV",
            "Eje delantero",
            "Disco ventilado para regenerativo",
        ),
        (
            "Batería",
            "Blazer EV",
            "Subsistema 12V",
            "Batería auxiliar de electrónica de control",
        ),
        ("Pistón", "F-150", "Bloque V6", "Pistón forjado EcoBoost"),
        ("Cigüeñal", "F-150", "Cárter", "Cigüeñal de acero forjado"),
        (
            "Disco de Embrague",
            "O 500 RS",
            "Volante motor",
            "Embrague monodisco servicio pesado",
        ),
        (
            "Alternador",
            "O 500 RS",
            "Compartimento trasero",
            "Alternador 24V alta capacidad",
        ),
        (
            "Disco de Embrague",
            "T680",
            "Caja de cambios",
            "Embrague cerámico doble disco",
        ),
        ("Alternador", "T680", "Motor MX-13", "Alternador brushless 160A"),
        ("Cigüeñal", "FH16", "Bloque D16K", "Cigüeñal templado por inducción"),
        (
            "Amortiguador",
            "FH16",
            "Cabina y eje",
            "Amortiguador hidráulico de carga pesada",
        ),
    ]
    for pieza_nombre, modelo_nombre, posicion, notas in compatibilidades_data:
        pieza = piezas_por_nombre.get(pieza_nombre)
        modelo = modelos.get(modelo_nombre)
        if pieza and modelo:
            _get_or_create(
                CompatibilidadPieza,
                {"pieza_id": pieza.id, "modelo_vehiculo_id": modelo.id},
                {"posicion": posicion, "notas": notas},
            )

    db.session.commit()
    print("Catálogo de vehículos y motores poblado exitosamente.")
