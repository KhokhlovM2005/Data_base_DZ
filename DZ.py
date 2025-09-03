import psycopg2



def create_db(cur):
    with conn.cursor() as cur:

        cur.execute("""
        CREATE TABLE IF NOT EXISTS client(
        id SERIAL PRIMARY KEY,
        name VARCHAR(60) NOT NULL,
        surname VARCHAR(60) NOT NULL,
        email VARCHAR(60) NOT NULL);
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS telephon_client(
        id SERIAL PRIMARY KEY,
        client_id INTEGER NOT NULL REFERENCES client(id) ON DELETE CASCADE,
        number VARCHAR(60) NOT NULL);
        """)


def add_client(conn, name, surname, email, numbers=None)->int:
    with conn.cursor() as cur:
        cur.execute("""
                INSERT INTO client(name, surname, email) VALUES(%s, %s, %s)
                RETURNING id
                """, (name, surname, email))

        client_id = cur.fetchone()[0]
        if numbers:
            if isinstance(numbers, str):
                numbers = [numbers]
            for number in numbers:
                cur.execute("""
                INSERT INTO telephon_client(client_id, number) VALUES(%s, %s)
                """, (client_id, number))
            conn.commit()

    print(f"Клиент {name} {surname} добавлен с ID {client_id}")
    return client_id


def add_phone(conn, client_id, number)->bool:
    with conn.cursor() as cur:
        cur.execute("""
        SELECT id FROM client WHERE id = %s;
        """,(client_id,))
        if  not cur.fetchone():
            print(f"Ошибка, клиента с {client_id} не существует")
            return False

        cur.execute("""
        INSERT INTO telephon_client(client_id, number) VALUES(%s, %s);        
        """, (client_id, number))
        conn.commit()
        print(f"Телефон {number} успешно добавлен клиенту ID {client_id}")
        return True  # Возвращаем True - операция успешна


def change_client(conn, client_id, name=None, surname=None, email=None, numbers=None) -> bool:
    with conn.cursor() as cur:  # Добавлено создание курсора
        # Обновляем данные клиента
        if name is not None:
            cur.execute("""
            UPDATE client SET name = %s WHERE id = %s
            """, (name, client_id))
        if surname is not None:
            cur.execute("""
            UPDATE client SET surname = %s WHERE id = %s
            """, (surname, client_id))
        if email is not None:
            cur.execute("""
            UPDATE client SET email = %s WHERE id = %s
            """, (email, client_id))

        # Обновляем телефоны (удаляем старые и добавляем новые)
        if numbers is not None:
            # # Удаляем существующие телефоны
            # cur.execute("""
            # DELETE FROM telephon_client WHERE client_id = %s
            # """, (client_id,))

            # Добавляем новые телефоны
            if isinstance(numbers, str):
                numbers = [numbers]
            for number in numbers:
                cur.execute("""
                INSERT INTO telephon_client(client_id, number) VALUES(%s, %s)
                """, (client_id, number))

        conn.commit()
        print(f"Данные клиента ID {client_id} успешно обновлены")
        return True

def delete_phone(conn, client_id, number)->bool:
    with conn.cursor() as cur:
        #Удаляем существующие телефоны
        cur.execute("""
        DELETE FROM telephon_client WHERE client_id = %s AND number = %s 
        """, (client_id, number))
        conn.commit()
        print(f"Телефон клиента ID {client_id} успешно удалены")
        return True

def delete_client(conn, id)->bool:
    with conn.cursor() as cur:
        #Удаляем клиента
        cur.execute("""
        DELETE FROM client WHERE id = %s 
        """, (id,))
        conn.commit()
        print(f"Клиент с ID {id} успешно удален")
        return True


def find_client(conn, name=None, surname=None, email=None, number=None):
    with conn.cursor() as cur:
        # Поиск по имени, фамилии или email
        if name or surname or email:
            cur.execute("""
            SELECT name, surname, email
            FROM client
            WHERE name = %s OR surname = %s OR email = %s;
            """, (name, surname, email))
            clients = cur.fetchall()

            if clients:
                print("Найденные клиенты:")
                for client in clients:
                    print(f"Имя: {client[0]}, Фамилия: {client[1]}, Email: {client[2]}")
                return clients
            else:
                print("Клиенты не найдены")
                return None

        # Поиск по номеру телефона
        elif number:
            cur.execute("""
            SELECT client_id 
            FROM telephon_client 
            WHERE number = %s;
            """, (number,))
            id_find = cur.fetchone()

            if id_find:
                cur.execute("""
                SELECT name, surname, email
                FROM client
                WHERE id = %s;
                """, (id_find[0],))
                client_data = cur.fetchone()

                if client_data:
                    print(f"Найден клиент по номеру {number}:")
                    print(f"Имя: {client_data[0]}, Фамилия: {client_data[1]}, Email: {client_data[2]}")
                    return client_data
                else:
                    print(f"Клиент с номером {number} не найден")
                    return None
            else:
                print(f"Номер телефона {number} не найден в базе")
                return None

        else:
            print("Не указаны параметры для поиска")
            return None


with psycopg2.connect(database="netology_db", user="postgres", password="Ctrhtn00!") as conn:

    create_db(conn)

    # client2_id = add_client(conn, "Даниил", "Даниленко", "den@mail.ru", "+79161774567")
    #client3_id = add_client(conn, "Петр", "Петров", "petr@mail.ru", ["+79169876543", "495-123-45-67"])
    #client4_id = add_client(conn, "Мария", "Сидорова", "maria@mail.ru")
    #add_phone(conn, 7, "+79161112233")
    # Изменяем данные клиента
    #change_client(conn, 1, name="Иван", surname="Иванов", email="ivan.new222@mail.ru", numbers="88005553535")
    #delete_phone(conn, 1, "+79161234567")
    #delete_client(conn, 3)
    find_client(conn, number="88005553535")

    # with conn.cursor() as cur:
    #     cur.execute("""
    #         SELECT * FROM telephon_client;
    #         """)
    #     print('fetchall', cur.fetchall())  # извлечь все строки



