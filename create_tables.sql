-- TRÄNINGS TRACKER SYSTEM - SQL Schema

-- 1. USERS
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    age INT,
    level VARCHAR(50),
    created_at DATE DEFAULT (CURRENT_DATE)
);

-- 2. EXERCISES
CREATE TABLE exercises (
    exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    muscle_group VARCHAR(50),
    equipment VARCHAR(50),
    type VARCHAR(50),
    description TEXT
);

-- 3. WORKOUT_PROGRAMS
CREATE TABLE workout_programs (
    program_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    goal VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 4. PROGRAM_EXERCISES (många-till-många koppling)
CREATE TABLE program_exercises (
    program_id INT NOT NULL,
    exercise_id INT NOT NULL,
    sets INT,
    reps INT,
    order_num INT,
    PRIMARY KEY (program_id, exercise_id),
    FOREIGN KEY (program_id) REFERENCES workout_programs(program_id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
);

-- 5. WORKOUTS
CREATE TABLE workouts (
    workout_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    program_id INT,
    date DATE NOT NULL,
    duration INT,
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (program_id) REFERENCES workout_programs(program_id)
);

-- 6. WORKOUT_SETS
CREATE TABLE workout_sets (
    set_id INT AUTO_INCREMENT PRIMARY KEY,
    workout_id INT NOT NULL,
    exercise_id INT NOT NULL,
    set_number INT,
    reps INT,
    weight DECIMAL(8,2),
    rest_time INT,
    FOREIGN KEY (workout_id) REFERENCES workouts(workout_id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
);

-- 7. USER_GOALS
CREATE TABLE user_goals (
    goal_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    exercise_id INT NOT NULL,
    target_weight DECIMAL(8,2),
    target_reps INT,
    deadline DATE,
    achieved BOOL DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
);

-- 8. PERSONAL_RECORDS
CREATE TABLE personal_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    exercise_id INT NOT NULL,
    max_weight DECIMAL(8,2),
    max_reps INT,
    date_achieved DATE,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
);