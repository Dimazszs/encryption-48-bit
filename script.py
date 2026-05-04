import random
import math
import time

# ГЕНЕРАЦИЯ RSA (48-бит)

def is_prime(num):
    if num < 2: return False
    if num in (2, 3): return True
    if num % 2 == 0 or num % 3 == 0: return False
    i = 5
    while i * i <= num:
        if num % i == 0 or num % (i + 2) == 0: return False
        i += 6
    return True

def generate_prime(bits):
    while True:
        p = random.getrandbits(bits)
        if is_prime(p): return p

def mod_inverse(e, phi):
    d_old, d_new = 0, 1
    r_old, r_new = phi, e
    while r_new != 0:
        quotient = r_old // r_new
        d_old, d_new = d_new, d_old - quotient * d_new
        r_old, r_new = r_new, r_old - quotient * r_new
    if d_old < 0:
        d_old += phi
    return d_old


# АЛГОРИТМ ВЗЛОМА (С ВИЗУАЛИЗАЦИЕЙ)


def crack_rsa(n, e, ciphertext):
    print(f"\n" + "="*50)
    print(f"НАЧИНАЕМ BRUTE FORCE")
    print(f"="*50)
    print(f"Наша цель разложить огромное число N на два простых.")
    print(f"N = {n}\n")
    
    limit = math.isqrt(n)
    start_time = time.time()
    p = 0
    iteration_count = 0
    
    # проходка по всем нечетным числам: 3 5 7 9...
    for i in range(3, limit + 1, 2):
        iteration_count += 1
        
        # получение остатка от деления
        remainder = n % i
        
        # Показываем первые 1000 итераций подробно
        if iteration_count <= 100:
            print(f"[Попытка {iteration_count}] Делим N на {i}...")
            print(f"   Математика: {n} % {i} = Остаток {remainder}")
            if remainder != 0:
                print("   -> Остаток есть. Это не наш ключ. Идем дальше.\n")
        
                
        elif iteration_count == 100:
            print("="*50)
            print("[!] Вывод текста в консоль сильно замедляет процессор!")
            print(f"[!] Показано 1000 итераций.")
            print(f"[!] Осталось проверить еще до {limit} вариантов. Ждите...")
            print("="*50 + "\n")
            
        # Показываем пульс программы каждые 2 миллиона итераций
        elif iteration_count % 2000000 == 0:
            print(f"[*] Прошло {iteration_count} попыток. Текущий делитель: {i}... продолжаем искать.")

        # остаток = 0 - шифр взломан
        if remainder == 0:
            end_time = time.time()
            print(f"\n" + "!"*50)
            print(f"НАЙДЕНО ИДЕАЛЬНОЕ СОВПАДЕНИЕ!")
            print(f"!"*50)
            print(f"[Победная попытка {iteration_count}] Делим N на {i}...")
            print(f"   Математика: {n} % {i} = Остаток 0 !!!")
            print(f"   -> N разделилось без остатка! Мы нашли первое число!")
            p = i
            break
            
    if p == 0:
        print("[!] Не удалось взломать.")
        return
        
    q = n // p
    
    print(f"\n[СТАТИСТИКА] Затрачено времени: {round(end_time - start_time, 2)} секунд")
    print(f"[НАХОДКА] Секретные простые числа: p = {p}, q = {q}")
    
    # Собираем приватный ключ
    phi = (p - 1) * (q - 1)
    d = mod_inverse(e, phi)
    print(f"[КЛЮЧ] Математически восстановлен приватный ключ (d) = {d}")
    
    # Расшифровываем
    print("\n--- РАСШИФРОВКА ТЕКСТА ---")
    decrypted_int = pow(ciphertext, d, n)
    
    decrypted_bytes = decrypted_int.to_bytes((decrypted_int.bit_length() + 7) // 8, 'big')
    try:
        decrypted_text = decrypted_bytes.decode('utf-8')
        print(f"[УСПЕХ] Секретное сообщение хакера: '{decrypted_text}'")
    except UnicodeDecodeError:
        print("[РЕЗУЛЬТАТ] Декодированы сырые байты")


# ЗАПУСК


print("Генерируем случайную цель...")
p = generate_prime(24)
q = generate_prime(24)
n = p * q 
e = 65537 

print(f"Сгенерирован публичный ключ: N={n}")
message = input("\nВведите короткое слово для шифровки (<=4 english letters): ")
message_bytes = message.encode('utf-8')
message_int = int.from_bytes(message_bytes, 'big')

if message_int >= n:
    print("Ошибка: Сообщение слишком длинное!")
else:
    ciphertext = pow(message_int, e, n)
    print(f"ЗАШИФРОВАННЫЙ ТЕКСТ (Hex): {hex(ciphertext)}")
    
    # Передаем зашифрованные данные во взломщик
    crack_rsa(n, e, ciphertext)