-- ============================================================================
-- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL
-- TALLER PRÁCTICO INTEGRADO: ANALÍTICA ACADÉMICA CON SQL Y TEXT-TO-SQL
-- Base de Datos: university.db (SQLite)
-- Archivo de Consultas Preparado para DBCode / SQLite CLI / Antigravity
-- ============================================================================

-- ============================================================================
-- Bloque A: Exploración, Ordenamiento y Filtros Básicos
-- ============================================================================

-- Punto A.1: Mostrar todos los registros de la tabla USUARIOS
-- Interpretación esperada: Permite auditar el censo completo de usuarios en la plataforma académica. Se observan 20 usuarios registrados (10 profesores con semestre 0 y 10 estudiantes con semestre activo).
SELECT ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE, ID_ROL
FROM USUARIOS;

-- Punto A.2: Mostrar únicamente el NOMBRE y APELLIDO de todos los usuarios
-- Interpretación esperada: Aplica una proyección mínima de datos personales. Es útil para generar listados de contacto o directorios institucionales respetando el principio de minimización de datos.
SELECT NOMBRE, APELLIDO
FROM USUARIOS;

-- Punto A.3: Mostrar todas las carreras ordenadas alfabéticamente de forma ascendente
-- Interpretación esperada: Organiza la oferta académica para interfaces de usuario o catálogos impresos, facilitando la búsqueda rápida de programas de pregrado por parte de aspirantes y directivos.
SELECT ID_CARRERA, NOMBRE, ID_FACULTAD
FROM CARRERAS
ORDER BY NOMBRE ASC;

-- Punto A.4: Mostrar los cursos ordenados alfabéticamente de forma descendente
-- Interpretación esperada: Muestra el inventario total de 71 asignaturas de la universidad en orden inverso. Permite verificar la nomenclatura curricular y detectar inconsistencias léxicas o tipográficas en los nombres de las asignaturas.
SELECT ID_CURSO, NOMBRE, ID_FACULTAD
FROM CURSOS
ORDER BY NOMBRE DESC;

-- Punto A.5: Mostrar los estudiantes que estén cursando el semestre 2
-- Interpretación esperada: Filtra la población estudiantil temprana para programas de retención o tutorías académicas. Se identifica que únicamente el estudiante Mads Nielsen se encuentra clasificado en el semestre 2.
SELECT ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE
FROM USUARIOS
WHERE SEMESTRE = 2 AND ID_ROL = 1;

-- Punto A.6: Mostrar los usuarios cuyo apellido sea 'Gomez'
-- Interpretación esperada: La consulta retorna un conjunto vacío (0 filas). Este resultado confirma que en el sistema actual no existen registros con el apellido 'Gomez', demostrando el funcionamiento correcto de la cláusula WHERE ante búsquedas sin coincidencias.
SELECT ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE, ID_ROL
FROM USUARIOS
WHERE APELLIDO = 'Gomez';

-- Punto A.7: Mostrar los estudiantes que pertenezcan al semestre 1 o al semestre 2
-- Interpretación esperada: Identifica a la cohorte de estudiantes de primer año (semestres 1 y 2), conformada por Cal Stone, Elisabeth Doppler y Mads Nielsen. Este segmento es crítico para el seguimiento de deserción y adaptación universitaria.
SELECT ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE
FROM USUARIOS
WHERE SEMESTRE IN (1, 2) AND ID_ROL = 1;

-- Punto A.8: Listar el ID_CURSO y el NOMBRE de asignaturas de Ingeniería (ID_FACULTAD = 1) con palabras clave de inteligencia o datos
-- Interpretación esperada: Filtra las materias del núcleo tecnológico moderno (Inteligencia Artificial, Machine Learning y Big Data). Se detectan 5 asignaturas clave: Aprendizaje Automático, Ciencia de Datos, Estructuras de Datos, Minería de Datos y Sistemas Inteligentes, esenciales para la planeación docente especializada.
SELECT ID_CURSO, NOMBRE
FROM CURSOS
WHERE ID_FACULTAD = 1
  AND (
    NOMBRE LIKE '%Inteligentes%'
    OR NOMBRE LIKE '%Aprendizaje%'
    OR NOMBRE LIKE '%Datos%'
  )
ORDER BY NOMBRE ASC;

-- ============================================================================
-- Bloque B: Manipulación de Datos — DML (INSERT, UPDATE, DELETE)
-- ============================================================================

-- Punto B.1: Insertar una nueva facultad en la tabla FACULTADES
-- Interpretación esperada: Permite registrar formalmente una nueva unidad académica divisional en el sistema para soportar futuros programas como Medicina o Enfermería.
INSERT INTO FACULTADES (ID_FACULTAD, NOMBRE)
VALUES (3, 'Facultad de Ciencias de la Salud');

-- Punto B.2: Eliminar la facultad recién insertada en el punto anterior
-- Interpretación esperada: Prueba el borrado controlado mediante llave primaria. Al no tener relaciones hijas dependientes en CARRERAS ni CURSOS, se asegura la integridad referencial.
DELETE FROM FACULTADES
WHERE ID_FACULTAD = 3;

-- Punto B.3: Verificar mediante una consulta SELECT que la facultad fue eliminada correctamente
-- Interpretación esperada: Comprobación de consistencia post-eliminación. El retorno vacío valida que el registro ya no persiste en el almacenamiento relacional.
SELECT * FROM FACULTADES WHERE ID_FACULTAD = 3;

-- Punto B.4: Insertar un nuevo estudiante en la tabla USUARIOS
-- Interpretación esperada: Simula la admisión y matrícula inicial de un estudiante de nuevo ingreso, asignándole ID_ROL = 1 (Estudiante) y semestre inicial 1.
INSERT INTO USUARIOS (ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE, ID_ROL)
VALUES (21, 'Carlos', 'Gómez', 1, 1);

-- Punto B.5: Verificar que el nuevo registro del estudiante se haya guardado correctamente
-- Interpretación esperada: Confirma la persistencia exitosa del nuevo usuario 'Carlos Gómez' con sus atributos de rol y semestre debidamente tipificados.
SELECT * FROM USUARIOS WHERE ID_USUARIO = 21;

-- Punto B.6: Actualizar el semestre del estudiante con ID_USUARIO = 21 a semestre 4
-- Interpretación esperada: Simula una homologación o avance curricular rápido de un estudiante admitido, reflejando el cambio de estado académico en su expediente.
UPDATE USUARIOS
SET SEMESTRE = 4
WHERE ID_USUARIO = 21;

-- Punto B.7: Eliminar el registro del estudiante ingresado
-- Interpretación esperada: Permite depurar registros de prueba o retiros tempranos de matrícula antes de consolidar la base de datos oficial.
DELETE FROM USUARIOS
WHERE ID_USUARIO = 21;

-- Punto B.8: Verificar que el registro del estudiante haya sido eliminado de la base de datos
-- Interpretación esperada: Auditoría de borrado completada: la consulta no arroja registros, dejando la tabla USUARIOS en su estado de catálogo original (20 registros).
SELECT * FROM USUARIOS WHERE ID_USUARIO = 21;

-- ============================================================================
-- Bloque C: Cruces Relacionales y Carteleras (INNER JOIN)
-- ============================================================================

-- Punto C.1: Mostrar cada carrera junto con el nombre de su facultad
-- Interpretación esperada: Evidencia la estructura organizacional de pregrado: 3 carreras pertenecen a 'Ingeniería y Ciencias' y 1 carrera a 'Humanidades y Ciencias Sociales'.
SELECT 
    c.ID_CARRERA,
    c.NOMBRE AS CARRERA,
    f.NOMBRE AS FACULTAD
FROM CARRERAS c
INNER JOIN FACULTADES f ON c.ID_FACULTAD = f.ID_FACULTAD;

-- Punto C.2: Mostrar el nombre de solo los usuarios que tienen rol de estudiante
-- Interpretación esperada: Segmenta de forma relacional al estamento estudiantil (10 usuarios), garantizando que las comunicaciones y convocatorias no se mezclen con el estamento docente.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE,
    u.APELLIDO,
    r.NOMBRE AS ROL
FROM USUARIOS u
INNER JOIN ROLES r ON u.ID_ROL = r.ID_ROL
WHERE r.NOMBRE = 'Estudiante';

-- Punto C.3: Mostrar el nombre de solo los usuarios que tienen rol de profesor
-- Interpretación esperada: Extrae el cuerpo profesoral activo (10 docentes), fundamental para la gestión de nómina, evaluación docente y asignación de carga lectiva.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE,
    u.APELLIDO,
    r.NOMBRE AS ROL
FROM USUARIOS u
INNER JOIN ROLES r ON u.ID_ROL = r.ID_ROL
WHERE r.NOMBRE = 'Profesor';

-- Punto C.4: Mostrar los cursos matriculados por cada estudiante
-- Interpretación esperada: Conecta 4 entidades (USUARIOS -> CURSOS_ESTUDIANTES -> CALENDARIO_CURSOS -> CURSOS) para auditar la matrícula individual de cada estudiante, permitiendo calcular el volumen de créditos cursados.
SELECT 
    u.NOMBRE || ' ' || u.APELLIDO AS ESTUDIANTE,
    c.NOMBRE AS CURSO
FROM USUARIOS u
INNER JOIN CURSOS_ESTUDIANTES ce ON u.ID_USUARIO = ce.ID_USUARIO
INNER JOIN CALENDARIO_CURSOS cc ON ce.ID_CALENDARIO = cc.ID_CALENDARIO
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
ORDER BY ESTUDIANTE, CURSO;

-- Punto C.5: Mostrar todos los cursos programados junto con el salón y edificio donde se dictan
-- Interpretación esperada: Cruce indispensable para la gestión de infraestructura física. Permite rastrear la distribución espacial de clases entre los 5 edificios y 42 aulas del campus universitario.
SELECT 
    cc.ID_CALENDARIO,
    c.NOMBRE AS CURSO,
    s.NOMBRE AS SALON,
    e.NOMBRE AS EDIFICIO
FROM CALENDARIO_CURSOS cc
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
INNER JOIN SALONES s ON cc.ID_SALON = s.ID_SALON
INNER JOIN EDIFICIOS e ON s.ID_EDIFICIO = e.ID_EDIFICIO
ORDER BY c.NOMBRE;

-- Punto C.6: Generar la cartelera de programación para el día Martes con docente y aula
-- Interpretación esperada: Genera la programación operativa del día martes. Esta cartelera es vital para el personal de logística, vigilancia, soporte audiovisual y orientación de la comunidad educativa.
SELECT 
    c.NOMBRE AS CURSO,
    cc.HORA_INICIO,
    cc.HORA_FIN,
    s.NOMBRE AS SALON,
    e.NOMBRE AS EDIFICIO,
    u.NOMBRE || ' ' || u.APELLIDO AS PROFESOR
FROM CALENDARIO_CURSOS cc
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
INNER JOIN SALONES s ON cc.ID_SALON = s.ID_SALON
INNER JOIN EDIFICIOS e ON s.ID_EDIFICIO = e.ID_EDIFICIO
INNER JOIN USUARIOS u ON cc.ID_PROFESOR = u.ID_USUARIO
WHERE cc.DIA = 'Martes'
ORDER BY cc.HORA_INICIO, c.NOMBRE;

-- Punto C.7: Mostrar el horario completo de un estudiante específico (Franziska Doppler, ID 17)
-- Interpretación esperada: Reconstruye la agenda semanal del estudiante. Permite evidenciar la carga lectiva y detectar visualmente posibles sobrecargas académicas o choques de agenda.
SELECT 
    u.NOMBRE || ' ' || u.APELLIDO AS ESTUDIANTE,
    cc.DIA,
    cc.HORA_INICIO,
    cc.HORA_FIN,
    c.NOMBRE AS CURSO,
    s.NOMBRE AS SALON
FROM CURSOS_ESTUDIANTES ce
INNER JOIN USUARIOS u ON ce.ID_USUARIO = u.ID_USUARIO
INNER JOIN CALENDARIO_CURSOS cc ON ce.ID_CALENDARIO = cc.ID_CALENDARIO
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
INNER JOIN SALONES s ON cc.ID_SALON = s.ID_SALON
WHERE u.ID_USUARIO = 17
ORDER BY 
    CASE cc.DIA
        WHEN 'Lunes' THEN 1
        WHEN 'Martes' THEN 2
        WHEN 'Miércoles' THEN 3
        WHEN 'Jueves' THEN 4
        WHEN 'Viernes' THEN 5
    END,
    cc.HORA_INICIO;

-- Punto C.8: Listar los profesores que dictan cursos en general y su estado de asignación en calendario
-- Interpretación esperada: Auditoría de talento docente: el 100% de los profesores registrados (10 docentes) tienen secciones activas en el calendario, lo que demuestra un aprovechamiento total de la planta docente.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE || ' ' || u.APELLIDO AS PROFESOR,
    CASE 
        WHEN cc.ID_PROFESOR IS NOT NULL THEN 'Con Cursos Asignados en Calendario'
        ELSE 'Sin Asignación en Calendario'
    END AS ESTADO_CALENDARIO
FROM USUARIOS u
LEFT JOIN (
    SELECT DISTINCT ID_PROFESOR 
    FROM CALENDARIO_CURSOS
) cc ON u.ID_USUARIO = cc.ID_PROFESOR
WHERE u.ID_ROL = 2
ORDER BY PROFESOR;

-- Punto C.9: Mostrar los profesores junto con los nombres de los cursos ofertados que orientan
-- Interpretación esperada: Mapea las líneas de especialidad temática de cada profesor. Facilita la evaluación de pertinencia del perfil docente con la asignatura asignada por el decanato.
SELECT DISTINCT 
    u.NOMBRE || ' ' || u.APELLIDO AS PROFESOR,
    c.NOMBRE AS CURSO
FROM CALENDARIO_CURSOS cc
INNER JOIN USUARIOS u ON cc.ID_PROFESOR = u.ID_USUARIO
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
ORDER BY PROFESOR, CURSO;

-- ============================================================================
-- Bloque D: Auditoría de Registros Huérfanos (LEFT JOIN / Subconsultas)
-- ============================================================================

-- Punto D.1: Identificar los estudiantes registrados sin ningún curso matriculado
-- Interpretación esperada: Detección crítica para gestión de admisiones: Cal Stone (semestre 1) y Elisabeth Doppler (semestre 1) están registrados en el sistema pero no inscribieron materias. Requieren intervención inmediata del área de registro para formalizar o cancelar su ingreso.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE,
    u.APELLIDO,
    u.SEMESTRE
FROM USUARIOS u
LEFT JOIN CURSOS_ESTUDIANTES ce ON u.ID_USUARIO = ce.ID_USUARIO
WHERE u.ID_ROL = 1 
  AND ce.ID_USUARIO IS NULL;

-- Punto D.2: Detectar qué cursos del catálogo no tienen ningún horario programado en el calendario
-- Interpretación esperada: Se identifican 35 asignaturas del catálogo sin apertura de grupos este periodo. Esta información permite a los comités curriculares evaluar si son materias electivas en receso o asignaturas obsoletas candidatas a reestructuración.
SELECT 
    c.ID_CURSO,
    c.NOMBRE AS CURSO
FROM CURSOS c
LEFT JOIN CALENDARIO_CURSOS cc ON c.ID_CURSO = cc.ID_CURSO
WHERE cc.ID_CURSO IS NULL
ORDER BY c.NOMBRE;

-- Punto D.3: Mostrar los cursos que existen en el sistema pero no tienen ningún estudiante matriculado
-- Interpretación esperada: 48 asignaturas no tienen demanda estudiantil registrada (incluyendo las no programadas y las programadas sin inscritos). Permite optimizar la planeación académica anual y evitar subutilización de recursos.
SELECT 
    c.ID_CURSO,
    c.NOMBRE AS CURSO
FROM CURSOS c
WHERE c.ID_CURSO NOT IN (
    SELECT DISTINCT cc.ID_CURSO
    FROM CALENDARIO_CURSOS cc
    INNER JOIN CURSOS_ESTUDIANTES ce ON cc.ID_CALENDARIO = ce.ID_CALENDARIO
)
ORDER BY c.NOMBRE;

-- Punto D.4: Identificar los cursos que sí están en el calendario pero tienen 0 estudiantes matriculados
-- Interpretación esperada: Se identifican 15 cursos ofertados con aula y docente asignado que no consiguieron ninguna inscripción (ej. 'Aprendizaje Automático', 'Diseño Mecánico', 'Ética'). Decisión clave: cerrar estas secciones para reasignar las horas docentes y los salones liberados.
SELECT DISTINCT 
    c.ID_CURSO,
    c.NOMBRE AS CURSO_OFERTADO_SIN_INSCRITOS
FROM CALENDARIO_CURSOS cc
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
LEFT JOIN CURSOS_ESTUDIANTES ce ON cc.ID_CALENDARIO = ce.ID_CALENDARIO
WHERE ce.ID_CALENDARIO IS NULL
ORDER BY c.NOMBRE;

-- ============================================================================
-- Bloque E: Agregaciones, Estadísticas y Cupos (GROUP BY / HAVING)
-- ============================================================================

-- Punto E.1: Contar cuántos estudiantes existen en total en la universidad
-- Interpretación esperada: Métrica demográfica macro: la institución cuenta actualmente con un censo de 10 estudiantes activos.
SELECT COUNT(*) AS TOTAL_ESTUDIANTES
FROM USUARIOS
WHERE ID_ROL = 1;

-- Punto E.2: Mostrar en una sola consulta el total de profesores y el total de estudiantes
-- Interpretación esperada: Muestra la relación docente-estudiante global (10 estudiantes / 10 profesores = ratio 1:1 en esta muestra). Fundamental para análisis de equilibrio presupuestal y capacidad institucional.
SELECT 
    SUM(CASE WHEN ID_ROL = 1 THEN 1 ELSE 0 END) AS TOTAL_ESTUDIANTES,
    SUM(CASE WHEN ID_ROL = 2 THEN 1 ELSE 0 END) AS TOTAL_PROFESORES
FROM USUARIOS;

-- Punto E.3: Calcular el promedio del semestre en el que se encuentran los estudiantes
-- Interpretación esperada: El promedio semestral se sitúa en 3.60, lo que indica una población mayoritariamente ubicada en el ciclo intermedio de su formación profesional.
SELECT ROUND(AVG(SEMESTRE), 2) AS PROMEDIO_SEMESTRE
FROM USUARIOS
WHERE ID_ROL = 1;

-- Punto E.4: Mostrar el estudiante (o estudiantes) que cursa el semestre más alto
-- Interpretación esperada: Magnus Nielsen cursa el semestre 6 (el nivel más avanzado de la base). Este grupo prioritario requiere preparación temprana de prácticas empresariales, opción de grado y trámites de egreso.
SELECT ID_USUARIO, NOMBRE, APELLIDO, SEMESTRE
FROM USUARIOS
WHERE ID_ROL = 1 
  AND SEMESTRE = (
    SELECT MAX(SEMESTRE) FROM USUARIOS WHERE ID_ROL = 1
  );

-- Punto E.5: Mostrar la cantidad de cursos ofertados por cada facultad
-- Interpretación esperada: Ingeniería y Ciencias concentra 31 cursos ofertados frente a solo 5 de Humanidades y Ciencias Sociales, reflejando el sesgo disciplinar y la mayor demanda de cursos técnicos de ciencias exactas.
SELECT 
    f.NOMBRE AS FACULTAD,
    COUNT(DISTINCT cc.ID_CURSO) AS CURSOS_OFERTADOS
FROM FACULTADES f
INNER JOIN CURSOS c ON f.ID_FACULTAD = c.ID_FACULTAD
INNER JOIN CALENDARIO_CURSOS cc ON c.ID_CURSO = cc.ID_CURSO
GROUP BY f.ID_FACULTAD, f.NOMBRE;

-- Punto E.6: Mostrar las facultades que tienen más de 3 carreras asociadas
-- Interpretación esperada: Retorna 0 filas. Ninguna facultad supera estrictamente las 3 carreras (Ingeniería tiene exactamente 3 y Humanidades tiene 1). Valida el control estricto de umbrales condicionales con HAVING.
SELECT 
    f.NOMBRE AS FACULTAD,
    COUNT(c.ID_CARRERA) AS TOTAL_CARRERAS
FROM FACULTADES f
INNER JOIN CARRERAS c ON f.ID_FACULTAD = c.ID_FACULTAD
GROUP BY f.ID_FACULTAD, f.NOMBRE
HAVING COUNT(c.ID_CARRERA) > 3;

-- Punto E.7: Mostrar la cantidad de estudiantes matriculados por cada carrera
-- Interpretación esperada: Ingeniería Mecánica lidera con 4 estudiantes, seguida de Ingeniería de Sistemas (3), Matemáticas Aplicadas (2) y Filosofía (1). Sirve de insumo para la distribución de presupuestos operativos por programa.
SELECT 
    c.NOMBRE AS CARRERA,
    COUNT(ce.ID_USUARIO) AS TOTAL_ESTUDIANTES
FROM CARRERAS c
LEFT JOIN CARRERAS_ESTUDIANTES ce ON c.ID_CARRERA = ce.ID_CARRERA
GROUP BY c.ID_CARRERA, c.NOMBRE
ORDER BY TOTAL_ESTUDIANTES DESC;

-- Punto E.8: Identificar la carrera con mayor cantidad de estudiantes matriculados
-- Interpretación esperada: Ingeniería Mecánica es el programa con mayor demanda estudiantil actual (4 estudiantes), lo que justifica priorizar inversiones en sus laboratorios de termofluidos y diseño.
SELECT 
    c.NOMBRE AS CARRERA,
    COUNT(ce.ID_USUARIO) AS TOTAL_ESTUDIANTES
FROM CARRERAS c
INNER JOIN CARRERAS_ESTUDIANTES ce ON c.ID_CARRERA = ce.ID_CARRERA
GROUP BY c.ID_CARRERA, c.NOMBRE
ORDER BY TOTAL_ESTUDIANTES DESC
LIMIT 1;

-- Punto E.9: Mostrar el edificio con mayor cantidad de salones registrados
-- Interpretación esperada: El Edificio 1 cuenta con 10 salones, siendo el principal núcleo de infraestructura para la asignación de aulas de cátedra magistral.
SELECT 
    e.NOMBRE AS EDIFICIO,
    COUNT(s.ID_SALON) AS TOTAL_SALONES
FROM EDIFICIOS e
INNER JOIN SALONES s ON e.ID_EDIFICIO = s.ID_EDIFICIO
GROUP BY e.ID_EDIFICIO, e.NOMBRE
ORDER BY TOTAL_SALONES DESC
LIMIT 1;

-- Punto E.10: Total de cursos y secciones que orienta cada docente (profesores con más carga)
-- Interpretación esperada: Identifica la distribución de carga docente. Se observa una asignación equilibrada entre 7 y 8 secciones por profesor, previniendo riesgos de agotamiento y garantizando equidad salarial por horas de clase.
SELECT 
    u.NOMBRE || ' ' || u.APELLIDO AS PROFESOR,
    COUNT(DISTINCT cc.ID_CURSO) AS CURSOS_DISTINTOS,
    COUNT(cc.ID_CALENDARIO) AS TOTAL_SECCIONES
FROM CALENDARIO_CURSOS cc
INNER JOIN USUARIOS u ON cc.ID_PROFESOR = u.ID_USUARIO
GROUP BY u.ID_USUARIO, PROFESOR
ORDER BY TOTAL_SECCIONES DESC;

-- Punto E.11: Mostrar el número de matrículas (asignaturas inscritas) realizadas por cada estudiante
-- Interpretación esperada: Muestra contrastes notables: Franziska Doppler tiene 28 inscripciones y Jonas Kahnwald 24, mientras que Cal Stone y Elisabeth Doppler tienen 0. Esto evidencia una necesidad de topar las inscripciones máximas por semestre en el reglamento.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE || ' ' || u.APELLIDO AS ESTUDIANTE,
    COUNT(ce.ID_CALENDARIO) AS TOTAL_MATRICULAS
FROM USUARIOS u
LEFT JOIN CURSOS_ESTUDIANTES ce ON u.ID_USUARIO = ce.ID_USUARIO
WHERE u.ID_ROL = 1
GROUP BY u.ID_USUARIO, ESTUDIANTE
ORDER BY TOTAL_MATRICULAS DESC;

-- Punto E.12: Listar los estudiantes que están matriculados en menos de 10 cursos
-- Interpretación esperada: Detecta estudiantes con carga académica reducida (menos de 10 cursos): Cal Stone (0), Elisabeth Doppler (0) y Mads Nielsen (9). Permite ofrecerles asesoría para nivelación de malla curricular.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE || ' ' || u.APELLIDO AS ESTUDIANTE,
    COUNT(ce.ID_CALENDARIO) AS TOTAL_MATRICULAS
FROM USUARIOS u
LEFT JOIN CURSOS_ESTUDIANTES ce ON u.ID_USUARIO = ce.ID_USUARIO
WHERE u.ID_ROL = 1
GROUP BY u.ID_USUARIO, ESTUDIANTE
HAVING COUNT(ce.ID_CALENDARIO) < 10
ORDER BY TOTAL_MATRICULAS ASC;

-- Punto E.13: Identificar el curso con mayor cantidad de inscripciones y de estudiantes únicos
-- Interpretación esperada: 'Álgebra Lineal' es la asignatura más demandada institucionalmente (14 inscripciones y 7 estudiantes únicos). Como curso básico transversal de ingeniería, debe contar con monitores y tutorías reforzadas.
SELECT 
    c.NOMBRE AS CURSO,
    COUNT(ce.ID_USUARIO) AS TOTAL_INSCRIPCIONES,
    COUNT(DISTINCT ce.ID_USUARIO) AS ESTUDIANTES_UNICOS
FROM CURSOS c
INNER JOIN CALENDARIO_CURSOS cc ON c.ID_CURSO = cc.ID_CURSO
INNER JOIN CURSOS_ESTUDIANTES ce ON cc.ID_CALENDARIO = ce.ID_CALENDARIO
GROUP BY c.ID_CURSO, c.NOMBRE
ORDER BY TOTAL_INSCRIPCIONES DESC
LIMIT 1;

-- Punto E.14: Análisis de Demanda y Cupos: Secciones con 5 o más estudiantes inscritos
-- Interpretación esperada: Monitorea la saturación de cupos: destaca las secciones con 7 y 6 inscritos de Álgebra Lineal y Cálculo Integral. Permite anticipar cuándo abrir grupos paralelos antes de sobrepasar el cupo máximo permitido (30 cupos).
SELECT 
    cc.ID_CALENDARIO,
    c.NOMBRE AS CURSO,
    cc.DIA,
    cc.CUPO AS CUPO_MAXIMO,
    COUNT(ce.ID_USUARIO) AS INSCRITOS_ACTUALES,
    ROUND((COUNT(ce.ID_USUARIO) * 100.0 / cc.CUPO), 1) AS PORCENTAJE_OCUPACION
FROM CALENDARIO_CURSOS cc
INNER JOIN CURSOS c ON cc.ID_CURSO = c.ID_CURSO
LEFT JOIN CURSOS_ESTUDIANTES ce ON cc.ID_CALENDARIO = ce.ID_CALENDARIO
GROUP BY cc.ID_CALENDARIO, c.NOMBRE, cc.DIA, cc.CUPO
HAVING COUNT(ce.ID_USUARIO) >= 5
ORDER BY INSCRITOS_ACTUALES DESC;

-- ============================================================================
-- Parte II: Retos Integradores e Inteligencia Artificial
-- ============================================================================

-- Punto Reto.1: Reto Integrador 1: Carga Académica por Carrera (Agregación Múltiple sin producto cartesiano)
-- Interpretación esperada: Resumen ejecutivo institucional: cruza dos relaciones N:M independientes (CURSOS_CARRERAS y CARRERAS_ESTUDIANTES) mediante Common Table Expressions (CTEs). Esto previene el clásico error de producto cartesiano que inflaría los conteos al multiplicar cursos por estudiantes.
WITH CursosPorCarrera AS (
    SELECT 
        ID_CARRERA, 
        COUNT(DISTINCT ID_CURSO) AS TOTAL_CURSOS_MALLA
    FROM CURSOS_CARRERAS
    GROUP BY ID_CARRERA
),
EstudiantesPorCarrera AS (
    SELECT 
        ID_CARRERA, 
        COUNT(DISTINCT ID_USUARIO) AS TOTAL_ESTUDIANTES
    FROM CARRERAS_ESTUDIANTES
    GROUP BY ID_CARRERA
)
SELECT 
    car.NOMBRE AS CARRERA,
    fac.NOMBRE AS FACULTAD,
    COALESCE(cpc.TOTAL_CURSOS_MALLA, 0) AS TOTAL_CURSOS_MALLA,
    COALESCE(epc.TOTAL_ESTUDIANTES, 0) AS TOTAL_ESTUDIANTES_MATRICULADOS
FROM CARRERAS car
INNER JOIN FACULTADES fac ON car.ID_FACULTAD = fac.ID_FACULTAD
LEFT JOIN CursosPorCarrera cpc ON car.ID_CARRERA = cpc.ID_CARRERA
LEFT JOIN EstudiantesPorCarrera epc ON car.ID_CARRERA = epc.ID_CARRERA
ORDER BY car.NOMBRE;

-- Punto Reto.2: Reto Integrador 2: Auditoría Text-to-SQL con el Agente de Antigravity (Cruces de Horario)
-- Interpretación esperada: Auditoría crítica Text-to-SQL: el modelo de IA identificó exitosamente 53 eventos de conflicto donde estudiantes están inscritos a la misma hora y el mismo día en 2 o más materias distintas. Aspectos clave auditados: 1) Se utilizó 'c1.ID_CALENDARIO < c2.ID_CALENDARIO' para evitar comparar una sección consigo misma y eliminar duplicados especulares (A,B vs B,A). 2) Se evidencia la ausencia crítica de reglas de validación en el software de matrículas, requiriendo un disparador (trigger) que impida inscribir clases en conflicto horario.
SELECT 
    u.ID_USUARIO,
    u.NOMBRE || ' ' || u.APELLIDO AS ESTUDIANTE,
    c1.DIA,
    c1.HORA_INICIO,
    c1.HORA_FIN,
    cur1.NOMBRE AS CURSO_1,
    cur2.NOMBRE AS CURSO_2
FROM CURSOS_ESTUDIANTES ce1
JOIN CALENDARIO_CURSOS c1 ON ce1.ID_CALENDARIO = c1.ID_CALENDARIO
JOIN CURSOS cur1 ON c1.ID_CURSO = cur1.ID_CURSO
JOIN CURSOS_ESTUDIANTES ce2 ON ce1.ID_USUARIO = ce2.ID_USUARIO
JOIN CALENDARIO_CURSOS c2 ON ce2.ID_CALENDARIO = c2.ID_CALENDARIO
JOIN CURSOS cur2 ON c2.ID_CURSO = cur2.ID_CURSO
JOIN USUARIOS u ON ce1.ID_USUARIO = u.ID_USUARIO
WHERE c1.ID_CALENDARIO < c2.ID_CALENDARIO
  AND c1.DIA = c2.DIA
  AND c1.HORA_INICIO = c2.HORA_INICIO
ORDER BY ESTUDIANTE, c1.DIA, c1.HORA_INICIO;
