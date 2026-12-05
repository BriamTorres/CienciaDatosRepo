// ============================================================================
// TALLER PRÁCTICO DE BASES DE DATOS NoSQL (MongoDB Atlas)
// Especialización en Ciencia de Datos
// ============================================================================
// Base de datos: ecommerce_taller
// Colecciones:
//   1. clientes:  _id, nombre, email, ciudad, segmento, fecha_registro, direccion {pais, depto}
//   2. ordenes:   _id, id_cliente, fecha_orden, canal_venta, metodo_pago, estado,
//                 tiempo_entrega_dias, items [{id_producto, cantidad, precio_unit}], total_orden, resena
//   3. productos: _id, sku, nombre, categoria, marca, precio_base ("$47.38"), stock,
//                 atributos {color, talla, peso_kg}
//
// URI de conexión (configurar en MongoDB for VS Code):
// mongodb+srv://estudiante_taller:claseIA@cluster0.wrt7oj0.mongodb.net/
// ============================================================================

use('ecommerce_taller');


// ============================================================================
// NIVEL 1: BAJO (Consultas Básicas, Filtros Simples y Proyecciones)
// ============================================================================

// Consulta 1: Inspección inicial de documentos
// Recupera un único documento de cada colección (clientes, ordenes y productos)
// para verificar la estructura real de sus campos y tipos de datos.
db.clientes.findOne();
db.ordenes.findOne();
db.productos.findOne();


// Consulta 2: Filtrado exacto por categoría
// Lista el sku, nombre, marca y stock (excluyendo el _id) de todos los productos
// que pertenecen a la categoría 'Hogar'.
db.productos.find(
  { categoria: 'Hogar' },
  { _id: 0, sku: 1, nombre: 1, marca: 1, stock: 1 }
);


// Consulta 3: Operadores relacionales en inventario
// Encuentra todos los productos cuyo stock sea menor o igual a 15 unidades,
// ordenados de menor a mayor stock.
db.productos.find(
  { stock: { $lte: 15 } }
).sort({ stock: 1 });


// Consulta 4: Filtro múltiple con $in
// Obtén todas las órdenes cuyo estado sea 'Cancelada' o 'Devuelta',
// mostrando únicamente _id, id_cliente, estado y total_orden.
db.ordenes.find(
  { estado: { $in: ['Cancelada', 'Devuelta'] } },
  { _id: 1, id_cliente: 1, estado: 1, total_orden: 1 }
);


// Consulta 5: Detección de valores nulos
// Cuenta cuántos clientes tienen el campo ciudad igual a null o inexistente,
// y muestra los primeros 5 registros encontrados.
db.clientes.countDocuments({ ciudad: null });
db.clientes.find({ ciudad: null }).limit(5);


// Consulta 6: Consultas sobre documentos embebidos (Dot Notation)
// Lista el nombre, email y segmento de todos los clientes cuya dirección
// (direccion.pais) corresponda a 'Colombia' o 'Cuba'.
db.clientes.find(
  { 'direccion.pais': { $in: ['Colombia', 'Cuba'] } },
  { _id: 0, nombre: 1, email: 1, segmento: 1 }
);


// Consulta 7: Búsqueda por atributos anidados
// Encuentra todos los productos de color 'Negro' (atributos.color) y talla 'XL'
// (atributos.talla), ordenados descendentemente por atributos.peso_kg.
db.productos.find(
  { 'atributos.color': 'Negro', 'atributos.talla': 'XL' }
).sort({ 'atributos.peso_kg': -1 });


// Consulta 8: Rangos numéricos y canal de venta
// Recupera las órdenes realizadas por el canal_venta 'Web' cuyo total_orden
// esté estrictamente entre 500 y 1500 dólares.
db.ordenes.find({
  canal_venta: 'Web',
  total_orden: { $gt: 500, $lt: 1500 }
});


// Consulta 9: Expresiones regulares ($regex)
// Busca todos los clientes cuyo correo electrónico (email) pertenezca al
// dominio '@example.net' (sin distinguir mayúsculas o minúsculas).
db.clientes.find({
  email: { $regex: /@example\.net$/i }
});


// Consulta 10: Paginación y Top-N básico
// Obtén las 10 órdenes con mayor tiempo_entrega_dias, mostrando _id,
// canal_venta, estado y tiempo_entrega_dias.

db.ordenes.find(
  {},
  { _id: 1, canal_venta: 1, estado: 1, tiempo_entrega_dias: 1 }
).sort({ tiempo_entrega_dias: -1 }).limit(10);


// ============================================================================
// NIVEL 2: MEDIO (Consultas en Arreglos, Fechas y Pipelines de Agregación Básicos)
// ============================================================================

// Consulta 11: Filtrado de fechas con ISODate
// Encuentra todas las órdenes realizadas durante el primer trimestre del año 2026
// (entre 2026-01-01 y 2026-03-31), mostrando el total de órdenes encontradas.
db.ordenes.countDocuments({
  fecha_orden: {
    $gte: ISODate('2026-01-01T00:00:00Z'),
    $lte: ISODate('2026-03-31T23:59:59.999Z')
  }
});


// Consulta 12: Consultas sobre arreglos con $size
// Identifica las órdenes que contienen exactamente 3 productos distintos en su
// arreglo items y cuyo método de pago sea 'Tarjeta'.
db.ordenes.find({
  items: { $size: 3 },
  metodo_pago: 'Tarjeta'
});


// Consulta 13: Uso de $elemMatch en ítems de orden
// Busca las órdenes donde al menos un ítem dentro de items tenga una cantidad
// mayor o igual a 5 unidades y un precio_unit superior a 100.
db.ordenes.find({
  items: {
    $elemMatch: {
      cantidad: { $gte: 5 },
      precio_unit: { $gt: 100 }
    }
  }
});


// Consulta 14: Agregación básica — Ventas por canal y estado
// Utiliza aggregate() para calcular el número total de órdenes, el ingreso total
// ($sum de total_orden) y el ticket promedio ($avg) agrupados por canal_venta y estado.
db.ordenes.aggregate([
  {
    $group: {
      _id: { canal_venta: '$canal_venta', estado: '$estado' },
      total_ordenes: { $sum: 1 },
      ingreso_total: { $sum: '$total_orden' },
      ticket_promedio: { $avg: '$total_orden' }
    }
  },
  {
    $project: {
      _id: 0,
      canal_venta: '$_id.canal_venta',
      estado: '$_id.estado',
      total_ordenes: 1,
      ingreso_total: { $round: ['$ingreso_total', 2] },
      ticket_promedio: { $round: ['$ticket_promedio', 2] }
    }
  },
  { $sort: { ingreso_total: -1 } }
]);


// Consulta 15: Distribución geográfica de clientes
// Agrupa la colección clientes por direccion.pais y segmento para obtener el
// conteo de clientes en cada combinación, ordenado de mayor a menor cantidad.
db.clientes.aggregate([
  {
    $group: {
      _id: { pais: '$direccion.pais', segmento: '$segmento' },
      total_clientes: { $sum: 1 }
    }
  },
  {
    $project: {
      _id: 0,
      pais: '$_id.pais',
      segmento: '$_id.segmento',
      total_clientes: 1
    }
  },
  { $sort: { total_clientes: -1 } }
]);


// Consulta 16: Descomposición de arreglos con $unwind
// Descompone el arreglo items de las órdenes (excluyendo las 'Cancelada') para
// calcular las 10 referencias (id_producto) más vendidas según la suma total de cantidad.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  { $unwind: '$items' },
  {
    $group: {
      _id: '$items.id_producto',
      unidades_vendidas: { $sum: '$items.cantidad' }
    }
  },
  { $sort: { unidades_vendidas: -1 } },
  { $limit: 10 },
  {
    $project: {
      _id: 0,
      id_producto: '$_id',
      unidades_vendidas: 1
    }
  }
]);


// Consulta 17: Tiempos de entrega por método de pago
// Calcula el tiempo de entrega mínimo, promedio y máximo (tiempo_entrega_dias)
// por cada metodo_pago, considerando únicamente órdenes entregadas (no canceladas).
db.ordenes.aggregate([
  { $match: { estado: 'Entregada' } },
  {
    $group: {
      _id: '$metodo_pago',
      entrega_min_dias: { $min: '$tiempo_entrega_dias' },
      entrega_prom_dias: { $avg: '$tiempo_entrega_dias' },
      entrega_max_dias: { $max: '$tiempo_entrega_dias' },
      total_ordenes: { $sum: 1 }
    }
  },
  {
    $project: {
      _id: 0,
      metodo_pago: '$_id',
      entrega_min_dias: 1,
      entrega_prom_dias: { $round: ['$entrega_prom_dias', 2] },
      entrega_max_dias: 1,
      total_ordenes: 1
    }
  },
  { $sort: { entrega_prom_dias: 1 } }
]);


// Consulta 18: Auditoría de calidad de datos en reseñas
// Calcula qué porcentaje de las órdenes totales tienen el campo resena en null
// frente a las que sí tienen una reseña registrada (usa $cond dentro de $group).
db.ordenes.aggregate([
  {
    $group: {
      _id: null,
      total_ordenes: { $sum: 1 },
      sin_resena: {
        $sum: { $cond: [{ $eq: ['$resena', null] }, 1, 0] }
      },
      con_resena: {
        $sum: { $cond: [{ $ne: ['$resena', null] }, 1, 0] }
      }
    }
  },
  {
    $project: {
      _id: 0,
      total_ordenes: 1,
      sin_resena: 1,
      con_resena: 1,
      pct_sin_resena: {
        $round: [{ $multiply: [{ $divide: ['$sin_resena', '$total_ordenes'] }, 100] }, 2]
      },
      pct_con_resena: {
        $round: [{ $multiply: [{ $divide: ['$con_resena', '$total_ordenes'] }, 100] }, 2]
      }
    }
  }
]);


// Consulta 19: Antigüedad de clientes por año de registro
// Extrae el año de fecha_registro ($year) en la colección clientes y cuenta
// cuántos clientes se registraron por año, ordenando cronológicamente.
db.clientes.aggregate([
  {
    $group: {
      _id: { $year: '$fecha_registro' },
      total_clientes: { $sum: 1 }
    }
  },
  {
    $project: {
      _id: 0,
      anio_registro: '$_id',
      total_clientes: 1
    }
  },
  { $sort: { anio_registro: 1 } }
]);


// Consulta 20: Valorización de inventario por categoría
// Calcula el stock total disponible y el número de SKUs distintos por categoria
// en productos, filtrando solo categorías con más de 500 unidades en stock.
db.productos.aggregate([
  {
    $group: {
      _id: '$categoria',
      stock_total: { $sum: '$stock' },
      skus_distintos: { $addToSet: '$sku' }
    }
  },
  {
    $project: {
      _id: 0,
      categoria: '$_id',
      stock_total: 1,
      num_skus_distintos: { $size: '$skus_distintos' }
    }
  },
  { $match: { stock_total: { $gt: 500 } } },
  { $sort: { stock_total: -1 } }
]);


// ============================================================================
// NIVEL 3: ALTO (Cruces con $lookup, Limpieza de Tipos y Análisis Multidimensional)
// ============================================================================

// Consulta 21: Limpieza de precio_base y cálculo de valor real de inventario
// En productos, precio_base está como texto con símbolo $ (ej. "$47.38").
// Limpia el símbolo $, conviértelo a número ($toDouble) y calcula el valor
// monetario total del inventario (precio_numerico * stock) por categoria.
db.productos.aggregate([
  {
    $addFields: {
      precio_numerico: {
        $convert: {
          input: { $substrCP: [{ $ifNull: ['$precio_base', ''] }, 1, 20] },
          to: 'double',
          onError: 0,
          onNull: 0
        }
      }
    }
  },
  {
    $group: {
      _id: '$categoria',
      stock_total: { $sum: '$stock' },
      valor_inventario: { $sum: { $multiply: ['$precio_numerico', '$stock'] } }
    }
  },
  {
    $project: {
      _id: 0,
      categoria: '$_id',
      stock_total: 1,
      valor_inventario: { $round: ['$valor_inventario', 2] }
    }
  },
  { $sort: { valor_inventario: -1 } }
]);


// Consulta 22: Cruce $lookup entre Órdenes y Clientes
// Une ordenes con clientes (id_cliente -> _id) para calcular el gasto total
// acumulado y la cantidad de órdenes por segmento de cliente, excluyendo 'Cancelada'.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $lookup: {
      from: 'clientes',
      localField: 'id_cliente',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $group: {
      _id: '$cliente.segmento',
      cantidad_ordenes: { $sum: 1 },
      gasto_total_acumulado: { $sum: '$total_orden' }
    }
  },
  {
    $project: {
      _id: 0,
      segmento: '$_id',
      cantidad_ordenes: 1,
      gasto_total_acumulado: { $round: ['$gasto_total_acumulado', 2] }
    }
  },
  { $sort: { gasto_total_acumulado: -1 } }
]);


// Consulta 23: Ingresos reales por Categoría de Producto
// Realiza un $unwind de ordenes.items, haz un $lookup hacia productos
// (items.id_producto -> _id) y calcula los ingresos brutos (cantidad * precio_unit)
// y unidades vendidas por categoria y marca.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  { $unwind: '$items' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'producto'
    }
  },
  { $unwind: '$producto' },
  {
    $group: {
      _id: { categoria: '$producto.categoria', marca: '$producto.marca' },
      unidades_vendidas: {
        $sum: { $convert: { input: '$items.cantidad', to: 'double', onError: 0, onNull: 0 } }
      },
      ingresos_brutos: {
        $sum: {
          $multiply: [
            { $convert: { input: '$items.cantidad', to: 'double', onError: 0, onNull: 0 } },
            { $convert: { input: '$items.precio_unit', to: 'double', onError: 0, onNull: 0 } }
          ]
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      categoria: '$_id.categoria',
      marca: '$_id.marca',
      unidades_vendidas: 1,
      ingresos_brutos: { $round: ['$ingresos_brutos', 2] }
    }
  },
  { $sort: { ingresos_brutos: -1 } }
]);


// Consulta 24: Top 10 Clientes VIP (Pareto de ingresos)
// Identifica los 10 clientes con mayor facturación histórica (órdenes válidas),
// mostrando _id, nombre, email, direccion.pais, número de órdenes, ticket promedio y gasto total.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $group: {
      _id: '$id_cliente',
      num_ordenes: { $sum: 1 },
      ticket_promedio: { $avg: '$total_orden' },
      gasto_total: { $sum: '$total_orden' }
    }
  },
  { $sort: { gasto_total: -1 } },
  { $limit: 10 },
  {
    $lookup: {
      from: 'clientes',
      localField: '_id',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $project: {
      _id: 1,
      nombre: '$cliente.nombre',
      email: '$cliente.email',
      pais: '$cliente.direccion.pais',
      num_ordenes: 1,
      ticket_promedio: { $round: ['$ticket_promedio', 2] },
      gasto_total: { $round: ['$gasto_total', 2] }
    }
  }
]);


// Consulta 25: Detección de discrepancias de precios (precio_unit vs precio_base)
// Cruza ordenes (desempaquetando items) con productos, convierte precio_base a número
// y detecta los ítems vendidos donde precio_unit difiere en más de un 20% respecto al precio_base.
db.ordenes.aggregate([
  { $unwind: '$items' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'producto'
    }
  },
  { $unwind: '$producto' },
  {
    $addFields: {
      precio_base_num: {
        $convert: {
          input: { $substrCP: [{ $ifNull: ['$producto.precio_base', ''] }, 1, 20] },
          to: 'double',
          onError: 0,
          onNull: 0
        }
      },
      precio_unit_num: {
        $convert: { input: '$items.precio_unit', to: 'double', onError: 0, onNull: 0 }
      }
    }
  },
  { $match: { precio_base_num: { $gt: 0 } } },
  {
    $addFields: {
      diferencia_pct: {
        $abs: {
          $divide: [
            { $subtract: ['$precio_unit_num', '$precio_base_num'] },
            '$precio_base_num'
          ]
        }
      }
    }
  },
  { $match: { diferencia_pct: { $gt: 0.20 } } },
  {
    $project: {
      _id: 0,
      id_orden: '$_id',
      id_producto: '$items.id_producto',
      sku: '$producto.sku',
      precio_base: '$precio_base_num',
      precio_unit: '$precio_unit_num',
      diferencia_pct: { $round: [{ $multiply: ['$diferencia_pct', 100] }, 2] }
    }
  }
]);


// Consulta 26: Análisis de productos sin rotación (Left Anti-Join)
// Utiliza $lookup desde productos hacia ordenes para identificar todos los productos
// (_id, sku, nombre, categoria, stock) que nunca han sido incluidos en ninguna orden.
db.productos.aggregate([
  {
    $lookup: {
      from: 'ordenes',
      localField: '_id',
      foreignField: 'items.id_producto',
      as: 'ordenes_asociadas'
    }
  },
  { $match: { ordenes_asociadas: { $size: 0 } } },
  {
    $project: {
      _id: 1,
      sku: 1,
      nombre: 1,
      categoria: 1,
      stock: 1
    }
  }
]);


// Consulta 27: Tasa de cancelación por país y canal de venta
// Une ordenes con clientes y calcula, para cada direccion.pais y canal_venta,
// el total de órdenes, el total de órdenes 'Cancelada' y el porcentaje de cancelación.
db.ordenes.aggregate([
  {
    $lookup: {
      from: 'clientes',
      localField: 'id_cliente',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $group: {
      _id: { pais: '$cliente.direccion.pais', canal_venta: '$canal_venta' },
      total_ordenes: { $sum: 1 },
      total_canceladas: {
        $sum: { $cond: [{ $eq: ['$estado', 'Cancelada'] }, 1, 0] }
      }
    }
  },
  {
    $project: {
      _id: 0,
      pais: '$_id.pais',
      canal_venta: '$_id.canal_venta',
      total_ordenes: 1,
      total_canceladas: 1,
      porcentaje_cancelacion: {
        $round: [{ $multiply: [{ $divide: ['$total_canceladas', '$total_ordenes'] }, 100] }, 2]
      }
    }
  },
  { $sort: { porcentaje_cancelacion: -1, total_ordenes: -1 } }
]);


// Consulta 28: Análisis de estacionalidad mensual (Series de Tiempo)
// Agrupa las órdenes válidas por año y mes ($dateToString con formato "%Y-%m" sobre fecha_orden),
// calculando ingresos totales, número de órdenes y clientes únicos ($addToSet + $size) por mes.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $group: {
      _id: { $dateToString: { format: '%Y-%m', date: '$fecha_orden' } },
      ingresos_totales: { $sum: '$total_orden' },
      numero_ordenes: { $sum: 1 },
      clientes_set: { $addToSet: '$id_cliente' }
    }
  },
  {
    $project: {
      _id: 0,
      anio_mes: '$_id',
      ingresos_totales: { $round: ['$ingresos_totales', 2] },
      numero_ordenes: 1,
      clientes_unicos: { $size: '$clientes_set' }
    }
  },
  { $sort: { anio_mes: 1 } }
]);


// Consulta 29: Perfilamiento físico de envíos por categoría
// Calcula el peso total enviado (items.cantidad * productos.atributos.peso_kg)
// y el tiempo promedio de entrega por categoria de producto.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  { $unwind: '$items' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'producto'
    }
  },
  { $unwind: '$producto' },
  {
    $group: {
      _id: '$producto.categoria',
      peso_total_kg: {
        $sum: {
          $multiply: [
            { $convert: { input: '$items.cantidad', to: 'double', onError: 0, onNull: 0 } },
            { $convert: { input: '$producto.atributos.peso_kg', to: 'double', onError: 0, onNull: 0 } }
          ]
        }
      },
      tiempo_promedio_entrega_dias: { $avg: '$tiempo_entrega_dias' }
    }
  },
  {
    $project: {
      _id: 0,
      categoria: '$_id',
      peso_total_kg: { $round: ['$peso_total_kg', 2] },
      tiempo_promedio_entrega_dias: { $round: ['$tiempo_promedio_entrega_dias', 2] }
    }
  },
  { $sort: { peso_total_kg: -1 } }
]);


// Consulta 30: Consultas multifacéticas con $facet
// En una sola ejecución sobre ordenes, utiliza $facet para obtener simultáneamente:
// (a) Top 5 métodos de pago por ingreso,
// (b) Distribución de órdenes por estado, y
// (c) Estadísticas generales (mínimo, promedio, máximo y $stdDevPop) de total_orden.
db.ordenes.aggregate([
  {
    $facet: {
      top5_metodos_pago: [
        {
          $group: {
            _id: '$metodo_pago',
            ingreso_total: { $sum: '$total_orden' },
            cantidad_ordenes: { $sum: 1 }
          }
        },
        { $sort: { ingreso_total: -1 } },
        { $limit: 5 },
        {
          $project: {
            _id: 0,
            metodo_pago: '$_id',
            ingreso_total: { $round: ['$ingreso_total', 2] },
            cantidad_ordenes: 1
          }
        }
      ],
      distribucion_estado: [
        {
          $group: {
            _id: '$estado',
            cantidad: { $sum: 1 }
          }
        },
        { $project: { _id: 0, estado: '$_id', cantidad: 1 } },
        { $sort: { cantidad: -1 } }
      ],
      estadisticas_generales: [
        {
          $group: {
            _id: null,
            min_total: { $min: '$total_orden' },
            prom_total: { $avg: '$total_orden' },
            max_total: { $max: '$total_orden' },
            std_dev_total: { $stdDevPop: '$total_orden' }
          }
        },
        {
          $project: {
            _id: 0,
            min_total: { $round: ['$min_total', 2] },
            prom_total: { $round: ['$prom_total', 2] },
            max_total: { $round: ['$max_total', 2] },
            std_dev_total: { $round: ['$std_dev_total', 2] }
          }
        }
      ]
    }
  }
]);


// ============================================================================
// NIVEL 4: MUY ALTO (Analítica Avanzada, Funciones de Ventana, RFM y ML)
// ============================================================================

// Consulta 31: Funciones de ventana ($setWindowFields) — Ingresos acumulados y ranking
// Calcula los ingresos mensuales totales y utiliza $setWindowFields para obtener:
// (a) el acumulado histórico móvil (running total) de ingresos y
// (b) el promedio móvil de ventas de los últimos 3 meses.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $group: {
      _id: { $dateToString: { format: '%Y-%m', date: '$fecha_orden' } },
      ingreso_mensual: { $sum: '$total_orden' }
    }
  },
  {
    $setWindowFields: {
      sortBy: { _id: 1 },
      output: {
        acumulado_historico: {
          $sum: '$ingreso_mensual',
          window: { documents: ['unbounded', 'current'] }
        },
        promedio_movil_3m: {
          $avg: '$ingreso_mensual',
          window: { documents: [-2, 0] }
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      anio_mes: '$_id',
      ingreso_mensual: { $round: ['$ingreso_mensual', 2] },
      acumulado_historico: { $round: ['$acumulado_historico', 2] },
      promedio_movil_3m: { $round: ['$promedio_movil_3m', 2] }
    }
  },
  { $sort: { anio_mes: 1 } }
]);


// Consulta 32: Ranking de productos dentro de cada categoría ($denseRank)
// Calcula el ingreso total por producto y utiliza $setWindowFields particionando por categoria
// para asignar un ranking ($denseRank) y el porcentaje que representa sobre el total de su categoría.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  { $unwind: '$items' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'producto'
    }
  },
  { $unwind: '$producto' },
  {
    $group: {
      _id: {
        id_producto: '$producto._id',
        nombre: '$producto.nombre',
        categoria: '$producto.categoria'
      },
      ingreso_producto: {
        $sum: {
          $multiply: [
            { $convert: { input: '$items.cantidad', to: 'double', onError: 0, onNull: 0 } },
            { $convert: { input: '$items.precio_unit', to: 'double', onError: 0, onNull: 0 } }
          ]
        }
      }
    }
  },
  {
    $setWindowFields: {
      partitionBy: '$_id.categoria',
      sortBy: { ingreso_producto: -1 },
      output: {
        ranking_categoria: { $denseRank: {} },
        total_categoria: {
          $sum: '$ingreso_producto',
          window: { documents: ['unbounded', 'unbounded'] }
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      categoria: '$_id.categoria',
      ranking_categoria: 1,
      id_producto: '$_id.id_producto',
      nombre: '$_id.nombre',
      ingreso_producto: { $round: ['$ingreso_producto', 2] },
      pct_sobre_categoria: {
        $round: [{ $multiply: [{ $divide: ['$ingreso_producto', '$total_categoria'] }, 100] }, 2]
      }
    }
  },
  { $sort: { categoria: 1, ranking_categoria: 1 } }
]);


// Consulta 33: Segmentación de Clientes RFM (Recency, Frequency, Monetary)
// Sobre órdenes válidas calcula para cada cliente: Recency (días desde última compra hasta fecha máxima
// usando $dateDiff), Frequency (órdenes) y Monetary (gasto total), y clasifica en Alto, Medio, Bajo ($bucket/$switch).
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $setWindowFields: {
      output: {
        fecha_max_global: { $max: '$fecha_orden' }
      }
    }
  },
  {
    $group: {
      _id: '$id_cliente',
      ultima_compra: { $max: '$fecha_orden' },
      fecha_ref: { $max: '$fecha_max_global' },
      frequency: { $sum: 1 },
      monetary: { $sum: '$total_orden' }
    }
  },
  {
    $addFields: {
      recency_dias: {
        $dateDiff: { startDate: '$ultima_compra', endDate: '$fecha_ref', unit: 'day' }
      }
    }
  },
  {
    $addFields: {
      nivel_rfm: {
        $switch: {
          branches: [
            {
              case: {
                $and: [
                  { $lte: ['$recency_dias', 60] },
                  { $gte: ['$frequency', 4] },
                  { $gte: ['$monetary', 1500] }
                ]
              },
              then: 'Alto'
            },
            {
              case: {
                $and: [
                  { $lte: ['$recency_dias', 150] },
                  { $gte: ['$frequency', 2] }
                ]
              },
              then: 'Medio'
            }
          ],
          default: 'Bajo'
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      id_cliente: '$_id',
      recency_dias: 1,
      frequency: 1,
      monetary: { $round: ['$monetary', 2] },
      nivel_rfm: 1
    }
  },
  { $sort: { monetary: -1 } }
]);


// Consulta 34: Análisis de Cohortes de Retención por Año de Registro
// Cruza clientes y ordenes para agrupar clientes por año de registro (cohorte) y calcular
// cuántos clientes de esa cohorte realizaron compras en cada año calendario posterior.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $lookup: {
      from: 'clientes',
      localField: 'id_cliente',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $project: {
      id_cliente: 1,
      cohorte_registro: { $year: '$cliente.fecha_registro' },
      anio_compra: { $year: '$fecha_orden' }
    }
  },
  { $match: { $expr: { $gte: ['$anio_compra', '$cohorte_registro'] } } },
  {
    $group: {
      _id: { cohorte_registro: '$cohorte_registro', anio_compra: '$anio_compra' },
      clientes_activos: { $addToSet: '$id_cliente' }
    }
  },
  {
    $project: {
      _id: 0,
      cohorte_registro: '$_id.cohorte_registro',
      anio_compra: '$_id.anio_compra',
      clientes_unicos_activos: { $size: '$clientes_activos' }
    }
  },
  { $sort: { cohorte_registro: 1, anio_compra: 1 } }
]);


// Consulta 35: Market Basket Analysis (Pares de productos comprados juntos)
// En órdenes con 2 o más ítems distintos, genera combinaciones de pares de id_producto
// comprados en la misma orden ($reduce o doble $unwind con prodA < prodB) para hallar los 10 pares más frecuentes.
db.ordenes.aggregate([
  { $match: { 'items.1': { $exists: true } } },
  {
    $project: {
      prodsA: '$items.id_producto',
      prodsB: '$items.id_producto'
    }
  },
  { $unwind: '$prodsA' },
  { $unwind: '$prodsB' },
  { $match: { $expr: { $lt: ['$prodsA', '$prodsB'] } } },
  {
    $group: {
      _id: { prodA: '$prodsA', prodB: '$prodsB' },
      frecuencia_juntos: { $sum: 1 }
    }
  },
  { $sort: { frecuencia_juntos: -1 } },
  { $limit: 10 },
  {
    $project: {
      _id: 0,
      producto_A: '$_id.prodA',
      producto_B: '$_id.prodB',
      frecuencia_juntos: 1
    }
  }
]);


// Consulta 36: Tiempo promedio entre compras sucesivas por cliente (Inter-purchase Time)
// Ordena las compras de cada cliente cronológicamente y usa $setWindowFields con $shift
// para obtener la fecha de la orden anterior, calculando el promedio de días entre compras.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  {
    $setWindowFields: {
      partitionBy: '$id_cliente',
      sortBy: { fecha_orden: 1 },
      output: {
        fecha_anterior: {
          $shift: { output: '$fecha_orden', by: -1 }
        }
      }
    }
  },
  { $match: { fecha_anterior: { $ne: null } } },
  {
    $addFields: {
      dias_entre_compras: {
        $dateDiff: { startDate: '$fecha_anterior', endDate: '$fecha_orden', unit: 'day' }
      }
    }
  },
  {
    $group: {
      _id: '$id_cliente',
      transiciones: { $sum: 1 },
      promedio_dias_entre_compras: { $avg: '$dias_entre_compras' }
    }
  },
  {
    $project: {
      _id: 0,
      id_cliente: '$_id',
      transiciones: 1,
      promedio_dias_entre_compras: { $round: ['$promedio_dias_entre_compras', 2] }
    }
  },
  { $sort: { promedio_dias_entre_compras: 1 } }
]);


// Consulta 37: Detección de anomalías en órdenes (Z-Score por segmento)
// Calcula la media y desviación estándar de total_orden por segmento de cliente y etiqueta
// como 'Anomalía' aquellas órdenes cuyo total_orden supere en más de 2.5 desviaciones estándar la media.
db.ordenes.aggregate([
  {
    $lookup: {
      from: 'clientes',
      localField: 'id_cliente',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $setWindowFields: {
      partitionBy: '$cliente.segmento',
      output: {
        media_segmento: { $avg: '$total_orden' },
        std_segmento: { $stdDevPop: '$total_orden' }
      }
    }
  },
  {
    $addFields: {
      z_score: {
        $cond: [
          { $gt: ['$std_segmento', 0] },
          { $divide: [{ $subtract: ['$total_orden', '$media_segmento'] }, '$std_segmento'] },
          0
        ]
      }
    }
  },
  {
    $addFields: {
      etiqueta: {
        $cond: [{ $gt: ['$z_score', 2.5] }, 'Anomalía', 'Normal']
      }
    }
  },
  { $match: { etiqueta: 'Anomalía' } },
  {
    $project: {
      _id: 1,
      id_cliente: 1,
      segmento: '$cliente.segmento',
      total_orden: 1,
      media_segmento: { $round: ['$media_segmento', 2] },
      std_segmento: { $round: ['$std_segmento', 2] },
      z_score: { $round: ['$z_score', 2] },
      etiqueta: 1
    }
  },
  { $sort: { z_score: -1 } }
]);


// Consulta 38: Auditoría de integridad referencial y consistencia financiera
// Verifica en un solo pipeline si existen: (a) órdenes cuyo total_orden no coincida con la suma
// de cantidad * precio_unit de sus items (tolerancia > 0.01), y (b) órdenes cuyo id_cliente no exista en clientes.
db.ordenes.aggregate([
  {
    $facet: {
      inconsistencias_financieras: [
        {
          $addFields: {
            suma_items: {
              $reduce: {
                input: '$items',
                initialValue: 0,
                in: {
                  $add: [
                    '$$value',
                    {
                      $multiply: [
                        { $convert: { input: '$$this.cantidad', to: 'double', onError: 0, onNull: 0 } },
                        { $convert: { input: '$$this.precio_unit', to: 'double', onError: 0, onNull: 0 } }
                      ]
                    }
                  ]
                }
              }
            }
          }
        },
        {
          $addFields: {
            diferencia: { $abs: { $subtract: ['$total_orden', '$suma_items'] } }
          }
        },
        { $match: { diferencia: { $gt: 0.01 } } },
        {
          $project: {
            _id: 1,
            total_orden: 1,
            suma_items: { $round: ['$suma_items', 2] },
            diferencia: { $round: ['$diferencia', 2] }
          }
        }
      ],
      ordenes_huerfanas_cliente: [
        {
          $lookup: {
            from: 'clientes',
            localField: 'id_cliente',
            foreignField: '_id',
            as: 'cliente_match'
          }
        },
        { $match: { cliente_match: { $size: 0 } } },
        { $project: { _id: 1, id_cliente: 1, estado: 1, total_orden: 1 } }
      ]
    }
  }
]);


// Consulta 39: Análisis de elasticidad y descuento implícito
// Para cada producto, compara el precio_unit efectivo frente a su precio_base limpio,
// calculando el descuento promedio otorgado ((precio_base - precio_unit) / precio_base) y su correlación con unidades vendidas.
db.ordenes.aggregate([
  { $match: { estado: { $ne: 'Cancelada' } } },
  { $unwind: '$items' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'producto'
    }
  },
  { $unwind: '$producto' },
  {
    $addFields: {
      precio_base_num: {
        $convert: {
          input: { $substrCP: [{ $ifNull: ['$producto.precio_base', ''] }, 1, 20] },
          to: 'double',
          onError: 0,
          onNull: 0
        }
      },
      precio_unit_num: {
        $convert: { input: '$items.precio_unit', to: 'double', onError: 0, onNull: 0 }
      },
      cantidad_num: {
        $convert: { input: '$items.cantidad', to: 'double', onError: 0, onNull: 0 }
      }
    }
  },
  { $match: { precio_base_num: { $gt: 0 } } },
  {
    $addFields: {
      descuento_item: {
        $divide: [
          { $subtract: ['$precio_base_num', '$precio_unit_num'] },
          '$precio_base_num'
        ]
      }
    }
  },
  {
    $group: {
      _id: '$producto._id',
      sku: { $first: '$producto.sku' },
      nombre: { $first: '$producto.nombre' },
      descuento_promedio: { $avg: '$descuento_item' },
      unidades_vendidas: { $sum: '$cantidad_num' }
    }
  },
  {
    $setWindowFields: {
      output: {
        mean_x: { $avg: '$descuento_promedio' },
        mean_y: { $avg: '$unidades_vendidas' }
      }
    }
  },
  {
    $addFields: {
      dx: { $subtract: ['$descuento_promedio', '$mean_x'] },
      dy: { $subtract: ['$unidades_vendidas', '$mean_y'] }
    }
  },
  {
    $group: {
      _id: null,
      productos_analizados: { $sum: 1 },
      descuento_promedio_global_pct: {
        $avg: { $multiply: ['$descuento_promedio', 100] }
      },
      cov_num: { $sum: { $multiply: ['$dx', '$dy'] } },
      var_x: { $sum: { $pow: ['$dx', 2] } },
      var_y: { $sum: { $pow: ['$dy', 2] } },
      detalle_top10_descuento: {
        $topN: {
          n: 10,
          sortBy: { descuento_promedio: -1 },
          output: {
            id_producto: '$_id',
            sku: '$sku',
            nombre: '$nombre',
            descuento_promedio_pct: { $round: [{ $multiply: ['$descuento_promedio', 100] }, 2] },
            unidades_vendidas: '$unidades_vendidas'
          }
        }
      }
    }
  },
  {
    $project: {
      _id: 0,
      productos_analizados: 1,
      descuento_promedio_global_pct: { $round: ['$descuento_promedio_global_pct', 2] },
      correlacion_pearson_descuento_unidades: {
        $round: [
          {
            $cond: [
              { $gt: [{ $multiply: ['$var_x', '$var_y'] }, 0] },
              { $divide: ['$cov_num', { $sqrt: { $multiply: ['$var_x', '$var_y'] } }] },
              0
            ]
          },
          4
        ]
      },
      detalle_top10_descuento: 1
    }
  }
]);


// Consulta 40: Ingeniería de Características (ABT) para Modelo Predictivo
// Genera un dataset a nivel de cliente (_id) con variables demográficas (segmento, pais, antiguedad_dias),
// transaccionales (total_ordenes, tasa_cancelacion, gasto_total, ticket_promedio, tiempo_entrega_promedio),
// de diversidad (categorias_distintas_compradas, canal_preferido) y churn_flag (1 si >180 días sin comprar, 0 si no).
db.ordenes.aggregate([
  {
    $setWindowFields: {
      output: {
        fecha_referencia_global: { $max: '$fecha_orden' }
      }
    }
  },
  {
    $lookup: {
      from: 'clientes',
      localField: 'id_cliente',
      foreignField: '_id',
      as: 'cliente'
    }
  },
  { $unwind: '$cliente' },
  {
    $lookup: {
      from: 'productos',
      localField: 'items.id_producto',
      foreignField: '_id',
      as: 'productos_orden'
    }
  },
  {
    $group: {
      _id: '$id_cliente',
      segmento: { $first: '$cliente.segmento' },
      pais: { $first: '$cliente.direccion.pais' },
      fecha_registro: { $first: '$cliente.fecha_registro' },
      fecha_ref: { $max: '$fecha_referencia_global' },
      ultima_compra: { $max: '$fecha_orden' },
      total_ordenes: { $sum: 1 },
      ordenes_canceladas: {
        $sum: { $cond: [{ $eq: ['$estado', 'Cancelada'] }, 1, 0] }
      },
      gasto_total: {
        $sum: { $cond: [{ $ne: ['$estado', 'Cancelada'] }, '$total_orden', 0] }
      },
      ticket_promedio: {
        $avg: { $cond: [{ $ne: ['$estado', 'Cancelada'] }, '$total_orden', null] }
      },
      tiempo_entrega_promedio: { $avg: '$tiempo_entrega_dias' },
      categorias_arrays: { $push: '$productos_orden.categoria' },
      canales: { $push: '$canal_venta' }
    }
  },
  {
    $addFields: {
      categorias_planas: {
        $reduce: {
          input: '$categorias_arrays',
          initialValue: [],
          in: { $setUnion: ['$$value', '$$this'] }
        }
      },
      dias_sin_comprar: {
        $dateDiff: { startDate: '$ultima_compra', endDate: '$fecha_ref', unit: 'day' }
      },
      antiguedad_dias: {
        $dateDiff: { startDate: '$fecha_registro', endDate: '$fecha_ref', unit: 'day' }
      },
      conteo_canales: {
        Web: {
          $size: { $filter: { input: '$canales', as: 'c', cond: { $eq: ['$$c', 'Web'] } } }
        },
        Mobile: {
          $size: { $filter: { input: '$canales', as: 'c', cond: { $eq: ['$$c', 'Mobile'] } } }
        },
        Store: {
          $size: { $filter: { input: '$canales', as: 'c', cond: { $eq: ['$$c', 'Store'] } } }
        }
      }
    }
  },
  {
    $project: {
      _id: 1,
      segmento: 1,
      pais: 1,
      antiguedad_dias: 1,
      total_ordenes: 1,
      tasa_cancelacion: {
        $round: [{ $divide: ['$ordenes_canceladas', '$total_ordenes'] }, 4]
      },
      gasto_total: { $round: ['$gasto_total', 2] },
      ticket_promedio: { $round: [{ $ifNull: ['$ticket_promedio', 0] }, 2] },
      tiempo_entrega_promedio: { $round: ['$tiempo_entrega_promedio', 2] },
      categorias_distintas_compradas: { $size: '$categorias_planas' },
      canal_preferido: {
        $switch: {
          branches: [
            {
              case: {
                $and: [
                  { $gte: ['$conteo_canales.Web', '$conteo_canales.Mobile'] },
                  { $gte: ['$conteo_canales.Web', '$conteo_canales.Store'] }
                ]
              },
              then: 'Web'
            },
            {
              case: {
                $and: [
                  { $gte: ['$conteo_canales.Mobile', '$conteo_canales.Web'] },
                  { $gte: ['$conteo_canales.Mobile', '$conteo_canales.Store'] }
                ]
              },
              then: 'Mobile'
            }
          ],
          default: 'Store'
        }
      },
      churn_flag: {
        $cond: [{ $gt: ['$dias_sin_comprar', 180] }, 1, 0]
      }
    }
  },
  { $sort: { _id: 1 } }
]);
