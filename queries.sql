-- QUERY 1: Visa ett komplett träningspass med övningar
-- Denna query hämtar alla sets från ett specifikt träningspass
-- och visar övningsnamn, muskelgrupp, reps och vikt.
-- Använder JOIN mellan tre tabeller.

SELECT 
    w.date AS träningsdatum,
    e.name AS övning,
    e.muscle_group AS muskelgrupp,
    ws.set_number,
    ws.reps,
    ws.weight AS vikt_kg
FROM workouts w
JOIN workout_sets ws ON w.workout_id = ws.workout_id
JOIN exercises e ON ws.exercise_id = e.exercise_id
WHERE w.workout_id = 1
ORDER BY ws.set_number;


-- QUERY 2: Total träningsvolym per muskelgrupp för en användare
-- Krav: JOIN + Aggregation + GROUP BY (multi-relation query)
-- Denna query beräknar total träningsvolym (vikt × reps)
-- per muskelgrupp för en specifik användare.
-- Hjälper användaren se vilka muskelgrupper som tränats mest.

SELECT 
    e.muscle_group AS muskelgrupp,
    COUNT(DISTINCT w.workout_id) AS antal_pass,
    SUM(ws.reps) AS totala_reps,
    SUM(ws.weight * ws.reps) AS total_volym_kg
FROM workouts w
JOIN workout_sets ws ON w.workout_id = ws.workout_id
JOIN exercises e ON ws.exercise_id = e.exercise_id
WHERE w.user_id = 1
GROUP BY e.muscle_group
ORDER BY total_volym_kg DESC;


-- QUERY 3: Visa ett träningsprogram med alla övningar
-- Krav: JOIN (multi-relation query)
-- Denna query visar alla övningar i ett specifikt träningsprogram
-- med antal sets, reps och muskelgrupp.

SELECT 
    wp.name AS program_namn,
    wp.goal AS mål,
    e.name AS övning,
    e.muscle_group AS muskelgrupp,
    e.equipment AS utrustning,
    pe.sets,
    pe.reps,
    pe.order_num AS ordning
FROM workout_programs wp
JOIN program_exercises pe ON wp.program_id = pe.program_id
JOIN exercises e ON pe.exercise_id = e.exercise_id
WHERE wp.program_id = 1
ORDER BY pe.order_num;


-- QUERY 4: Träningsfrekvens per vecka för en användare
-- Krav: Aggregation + GROUP BY
-- Denna query visar hur många träningspass en användare
-- genomfört per vecka. Hjälper användaren följa sin konsistens.

SELECT 
    YEAR(w.date) AS år,
    WEEK(w.date) AS vecka,
    COUNT(*) AS antal_pass,
    SUM(w.duration) AS total_tid_min
FROM workouts w
WHERE w.user_id = 1
GROUP BY YEAR(w.date), WEEK(w.date)
ORDER BY år DESC, vecka DESC;


-- QUERY 5: Progressionsspårning - viktutveckling per övning
-- Denna query visar hur en användares maxvikt utvecklats
-- över tid för en specifik övning. Perfekt för att se progression.

SELECT 
    w.date AS datum,
    e.name AS övning,
    MAX(ws.weight) AS max_vikt_kg,
    MAX(ws.reps) AS max_reps
FROM workouts w
JOIN workout_sets ws ON w.workout_id = ws.workout_id
JOIN exercises e ON ws.exercise_id = e.exercise_id
WHERE w.user_id = 1 AND e.exercise_id = 1
GROUP BY w.date, e.name
ORDER BY w.date;