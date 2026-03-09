
DELIMITER //

CREATE TRIGGER update_personal_record
AFTER INSERT ON workout_sets
FOR EACH ROW
BEGIN
    DECLARE current_max DECIMAL(8,2);
    DECLARE current_user_id INT;
    
    -- Hämta user_id från workout
    SELECT user_id INTO current_user_id
    FROM workouts
    WHERE workout_id = NEW.workout_id;
    
    -- Hämta nuvarande rekord
    SELECT max_weight INTO current_max
    FROM personal_records
    WHERE user_id = current_user_id 
    AND exercise_id = NEW.exercise_id;
    
    -- Om inget rekord finns, skapa ett nytt
    IF current_max IS NULL THEN
        INSERT INTO personal_records (user_id, exercise_id, max_weight, max_reps, date_achieved)
        VALUES (current_user_id, NEW.exercise_id, NEW.weight, NEW.reps, 
                (SELECT date FROM workouts WHERE workout_id = NEW.workout_id));
    -- Om nytt rekord, uppdatera
    ELSEIF NEW.weight > current_max THEN
        UPDATE personal_records
        SET max_weight = NEW.weight,
            max_reps = NEW.reps,
            date_achieved = (SELECT date FROM workouts WHERE workout_id = NEW.workout_id)
        WHERE user_id = current_user_id 
        AND exercise_id = NEW.exercise_id;
    END IF;
END //

DELIMITER ;



DELIMITER //

CREATE FUNCTION calculate_1rm(weight DECIMAL(8,2), reps INT)
RETURNS DECIMAL(8,2)
DETERMINISTIC
BEGIN
    IF reps = 1 THEN
        RETURN weight;
    ELSE
        RETURN ROUND(weight * (1 + reps / 30.0), 2);
    END IF;
END //

DELIMITER ;

DELIMITER //

CREATE PROCEDURE get_user_summary(IN p_user_id INT)
BEGIN
    -- Grundläggande statistik
    SELECT 
        u.name AS användare,
        u.level AS nivå,
        COUNT(DISTINCT w.workout_id) AS totala_pass,
        COUNT(DISTINCT ws.exercise_id) AS unika_övningar,
        SUM(ws.weight * ws.reps) AS total_volym_kg,
        ROUND(AVG(w.duration), 0) AS snitt_tid_min
    FROM users u
    LEFT JOIN workouts w ON u.user_id = w.user_id
    LEFT JOIN workout_sets ws ON w.workout_id = ws.workout_id
    WHERE u.user_id = p_user_id
    GROUP BY u.user_id, u.name, u.level;
END //

DELIMITER ;