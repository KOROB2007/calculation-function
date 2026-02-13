import math


def calculate_function(x):
    """
    Вычисляет значение функции y = (-x * sqrt(x^2 - 96x)) / (2x * sin(x)) * e^x
    """
    try:
        # Проверка корректности входных данных
        if x == 0:
            raise ValueError("x не может быть равен 0 (деление на ноль)")

        # Вычисление подкоренного выражения
        under_sqrt = x ** 2 - 96 * x

        if under_sqrt < 0:
            raise ValueError(f"Подкоренное выражение ({under_sqrt}) отрицательное")

        # Вычисление знаменателя
        denominator = 2 * x * math.sin(x)

        if denominator == 0:
            raise ValueError("Знаменатель равен нулю")

        # Вычисление функции
        sqrt_val = math.sqrt(under_sqrt)
        numerator = -x * sqrt_val
        fraction = numerator / denominator
        y = fraction * math.exp(x)

        return y

    except ValueError as e:
        print(f"Ошибка в данных: {e}")
        return None
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return None


def analyze_value(y):
    """
    Анализирует значение функции: положительное/отрицательное, четное/нечетное
    """
    if y is None:
        return

    # Проверка на положительность/отрицательность
    if y > 0:
        sign = "положительное"
    elif y < 0:
        sign = "отрицательное"
    else:
        sign = "нулевое"

    # Проверка на четность/нечетность (для целых чисел)
    # Округляем до ближайшего целого для проверки
    rounded = round(y)
    if abs(y - rounded) < 1e-10:  # Если число близко к целому
        if rounded % 2 == 0:
            parity = "четное"
        else:
            parity = "нечетное"
    else:
        parity = "не является целым числом"

    return sign, parity


def main():
    """
    Основная функция программы
    """
    print("Программа для вычисления функции:")
    print("y = (-x * sqrt(x^2 - 96x)) / (2x * sin(x)) * e^x")
    print("-" * 50)

    try:
        # Ввод значения x
        x_input = input("Введите значение x: ")
        x = float(x_input)

        # Вычисление функции
        result = calculate_function(x)

        if result is not None:
            # Вывод результата
            print(f"\nРезультат вычисления:")
            print(f"y = {result:.10f}")

            # Анализ значения
            analysis = analyze_value(result)
            if analysis:
                sign, parity = analysis
                print(f"\nАнализ значения:")
                print(f"Значение {sign}")
                print(f"Число {parity}")

    except ValueError:
        print("Ошибка: введено некорректное число")
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()
