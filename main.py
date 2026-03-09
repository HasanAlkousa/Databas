# -*- coding: utf-8 -*-
import mysql.connector
from db_connection import get_connection
from datetime import date


def execute_query(query, params=None, fetch=False):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        if fetch:
            result = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            return result, columns
        else:
            conn.commit()
            print("Klart!")
            return cursor.lastrowid
    except mysql.connector.Error as err:
        print(f"Fel: {err}")
        return None
    finally:
        cursor.close()
        conn.close()


def print_table(rows, columns):
    if not rows:
        print("\nInga resultat hittades.")
        return

    widths = []
    for i, col in enumerate(columns):
        max_width = len(str(col))
        for row in rows:
            max_width = max(max_width, len(str(row[i])))
        widths.append(max_width)

    header = " | ".join(str(col).ljust(widths[i]) for i, col in enumerate(columns))
    print(f"\n{header}")
    print("-" * len(header))

    for row in rows:
        line = " | ".join(str(val).ljust(widths[i]) for i, val in enumerate(row))
        print(line)

    print(f"\n{len(rows)} rad(er) hittades.")


def add_user():
    print("\n--- LÄGG TILL ANVÄNDARE ---")
    name = input("Namn: ")
    email = input("E-post: ")
    age = input("Ålder: ")
    level = input("Nivå (Beginner/Intermediate/Advanced): ")

    query = """
        INSERT INTO users (name, email, age, level)
        VALUES (%s, %s, %s, %s)
    """
    result = execute_query(query, (name, email, int(age), level))
    if result:
        print(f"Användare '{name}' tillagd med ID: {result}")


def show_users():
    print("\n--- ALLA ANVÄNDARE ---")
    query = "SELECT user_id, name, email, age, level, created_at FROM users"
    result, columns = execute_query(query, fetch=True)
    print_table(result, columns)


def add_exercise():
    print("\n--- LÄGG TILL ÖVNING ---")
    name = input("Övningsnamn: ")
    muscle_group = input("Muskelgrupp (Chest/Back/Legs/Arms/Shoulders/Core): ")
    equipment = input("Utrustning (Barbell/Dumbbell/Machine/Bodyweight/Cable): ")
    exercise_type = input("Typ (Strength/Isolation/Endurance): ")
    description = input("Beskrivning: ")

    query = """
        INSERT INTO exercises (name, muscle_group, equipment, type, description)
        VALUES (%s, %s, %s, %s, %s)
    """
    result = execute_query(query, (name, muscle_group, equipment, exercise_type, description))
    if result:
        print(f"Övning '{name}' tillagd med ID: {result}")


def show_exercises():
    print("\n--- ALLA ÖVNINGAR ---")
    query = "SELECT exercise_id, name, muscle_group, equipment, type FROM exercises"
    result, columns = execute_query(query, fetch=True)
    print_table(result, columns)


def add_workout():
    print("\n--- LÄGG TILL TRÄNINGSPASS ---")
    show_users()
    user_id = input("\nVälj user_id: ")

    query = "SELECT program_id, name, goal FROM workout_programs WHERE user_id = %s"
    programs, cols = execute_query(query, (int(user_id),), fetch=True)
    if programs:
        print_table(programs, cols)
        program_id = input("Välj program_id (eller Enter för inget): ")
        program_id = int(program_id) if program_id else None
    else:
        print("Inga program hittade.")
        program_id = None

    workout_date = input("Datum (YYYY-MM-DD, Enter för idag): ")
    if not workout_date:
        workout_date = str(date.today())

    duration = input("Tid i minuter: ")
    notes = input("Anteckningar: ")

    query = """
        INSERT INTO workouts (user_id, program_id, date, duration, notes)
        VALUES (%s, %s, %s, %s, %s)
    """
    workout_id = execute_query(query, (int(user_id), program_id, workout_date, int(duration), notes))

    if workout_id:
        print(f"\nTräningspass skapat med ID: {workout_id}")
        add_sets = input("Vill du lägga till sets? (j/n): ")
        if add_sets.lower() == 'j':
            add_workout_sets(workout_id)


def add_workout_sets(workout_id):
    show_exercises()
    while True:
        print("\n--- LÄGG TILL SET ---")
        exercise_id = input("Exercise ID (eller 'klar' för att sluta): ")
        if exercise_id.lower() == 'klar':
            break

        set_number = input("Set nummer: ")
        reps = input("Reps: ")
        weight = input("Vikt (kg): ")
        rest_time = input("Vila (sekunder): ")

        query = """
            INSERT INTO workout_sets (workout_id, exercise_id, set_number, reps, weight, rest_time)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        execute_query(query, (workout_id, int(exercise_id), int(set_number),
                             int(reps), float(weight), int(rest_time)))


def show_workouts():
    print("\n--- ALLA TRÄNINGSPASS ---")
    query = """
        SELECT w.workout_id, u.name AS användare, w.date, w.duration AS minuter, w.notes
        FROM workouts w
        JOIN users u ON w.user_id = u.user_id
        ORDER BY w.date DESC
    """
    result, columns = execute_query(query, fetch=True)
    print_table(result, columns)


def show_workout_details():
    print("\n--- TRÄNINGSPASS DETALJER ---")
    show_workouts()
    workout_id = input("\nVälj workout_id: ")

    query = """
        SELECT e.name AS övning, e.muscle_group AS muskelgrupp,
               ws.set_number, ws.reps, ws.weight AS vikt_kg
        FROM workout_sets ws
        JOIN exercises e ON ws.exercise_id = e.exercise_id
        WHERE ws.workout_id = %s
        ORDER BY ws.set_number
    """
    result, columns = execute_query(query, (int(workout_id),), fetch=True)
    print_table(result, columns)


def show_volume_per_muscle():
    print("\n--- VOLYM PER MUSKELGRUPP ---")
    show_users()
    user_id = input("\nVälj user_id: ")

    query = """
        SELECT e.muscle_group AS muskelgrupp,
               COUNT(DISTINCT w.workout_id) AS antal_pass,
               SUM(ws.reps) AS totala_reps,
               SUM(ws.weight * ws.reps) AS total_volym_kg
        FROM workouts w
        JOIN workout_sets ws ON w.workout_id = ws.workout_id
        JOIN exercises e ON ws.exercise_id = e.exercise_id
        WHERE w.user_id = %s
        GROUP BY e.muscle_group
        ORDER BY total_volym_kg DESC
    """
    result, columns = execute_query(query, (int(user_id),), fetch=True)
    print_table(result, columns)


def show_progression():
    print("\n--- PROGRESSION ---")
    show_users()
    user_id = input("\nVälj user_id: ")
    show_exercises()
    exercise_id = input("Välj exercise_id: ")

    query = """
        SELECT w.date AS datum, e.name AS övning,
               MAX(ws.weight) AS max_vikt_kg, MAX(ws.reps) AS max_reps
        FROM workouts w
        JOIN workout_sets ws ON w.workout_id = ws.workout_id
        JOIN exercises e ON ws.exercise_id = e.exercise_id
        WHERE w.user_id = %s AND e.exercise_id = %s
        GROUP BY w.date, e.name
        ORDER BY w.date
    """
    result, columns = execute_query(query, (int(user_id), int(exercise_id)), fetch=True)
    print_table(result, columns)


def show_personal_records():
    print("\n--- PERSONLIGA REKORD ---")
    show_users()
    user_id = input("\nVälj user_id: ")

    query = """
        SELECT e.name AS övning, pr.max_weight AS max_vikt,
               pr.max_reps, pr.date_achieved AS datum
        FROM personal_records pr
        JOIN exercises e ON pr.exercise_id = e.exercise_id
        WHERE pr.user_id = %s
        ORDER BY pr.max_weight DESC
    """
    result, columns = execute_query(query, (int(user_id),), fetch=True)
    print_table(result, columns)


def calculate_one_rep_max():
    print("\n--- BERÄKNA 1RM (One Rep Max) ---")
    weight = input("Vikt (kg): ")
    reps = input("Antal reps: ")

    query = "SELECT calculate_1rm(%s, %s) AS estimated_1rm"
    result, columns = execute_query(query, (float(weight), int(reps)), fetch=True)
    if result:
        print(f"\nUppskattad 1RM: {result[0][0]} kg")


def show_user_summary():
    print("\n--- ANVÄNDARSAMMANFATTNING ---")
    show_users()
    user_id = input("\nVälj user_id: ")

    query = "CALL get_user_summary(%s)"
    result, columns = execute_query(query, (int(user_id),), fetch=True)
    print_table(result, columns)


def add_goal():
    print("\n--- LÄGG TILL MÅL ---")
    show_users()
    user_id = input("\nVälj user_id: ")
    show_exercises()
    exercise_id = input("Välj exercise_id: ")
    target_weight = input("Målvikt (kg): ")
    target_reps = input("Mål-reps: ")
    deadline = input("Deadline (YYYY-MM-DD): ")

    query = """
        INSERT INTO user_goals (user_id, exercise_id, target_weight, target_reps, deadline)
        VALUES (%s, %s, %s, %s, %s)
    """
    execute_query(query, (int(user_id), int(exercise_id), float(target_weight),
                         int(target_reps), deadline))


def show_goals():
    print("\n--- ALLA MÅL ---")
    show_users()
    user_id = input("\nVälj user_id: ")

    query = """
        SELECT e.name AS övning, ug.target_weight AS målvikt,
               ug.target_reps AS målreps, ug.deadline,
               CASE WHEN ug.achieved THEN 'Ja' ELSE 'Nej' END AS uppnått
        FROM user_goals ug
        JOIN exercises e ON ug.exercise_id = e.exercise_id
        WHERE ug.user_id = %s
    """
    result, columns = execute_query(query, (int(user_id),), fetch=True)
    print_table(result, columns)


def main_menu():
    while True:
        print("\n" + "=" * 50)
        print("    TRÄNINGS TRACKER SYSTEM")
        print("=" * 50)
        print("\nHANTERA DATA:")
        print("  1.  Visa alla användare")
        print("  2.  Lägg till användare")
        print("  3.  Visa alla övningar")
        print("  4.  Lägg till övning")
        print("  5.  Lägg till träningspass")
        print("  6.  Visa alla träningspass")

        print("\nSTATISTIK:")
        print("  7.  Visa träningspass detaljer")
        print("  8.  Volym per muskelgrupp")
        print("  9.  Progression per övning")
        print("  10. Personliga rekord")
        print("  11. Beräkna 1RM")
        print("  12. Användarsammanfattning")

        print("\nMÅL:")
        print("  13. Lägg till mål")
        print("  14. Visa mål")

        print("\n  0.  Avsluta")
        print("=" * 50)

        choice = input("\nVälj alternativ: ")

        if choice == "1":
            show_users()
        elif choice == "2":
            add_user()
        elif choice == "3":
            show_exercises()
        elif choice == "4":
            add_exercise()
        elif choice == "5":
            add_workout()
        elif choice == "6":
            show_workouts()
        elif choice == "7":
            show_workout_details()
        elif choice == "8":
            show_volume_per_muscle()
        elif choice == "9":
            show_progression()
        elif choice == "10":
            show_personal_records()
        elif choice == "11":
            calculate_one_rep_max()
        elif choice == "12":
            show_user_summary()
        elif choice == "13":
            add_goal()
        elif choice == "14":
            show_goals()
        elif choice == "0":
            print("\nHejdå! Träna hårt!")
            break
        else:
            print("\nOgiltigt val, försök igen.")

        input("\nTryck Enter för att fortsätta...")


if __name__ == "__main__":
    print("Ansluter till databasen...")
    from db_connection import test_connection
    if test_connection():
        main_menu()
    else:
        print("Kunde inte ansluta. Kontrollera db_connection.py")