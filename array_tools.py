#!/usr/bin/env python3
"""array-tools — мини-утилита для статистики числового ряда.

Программа принимает числа двумя способами:
  * позиционными аргументами командной строки;
  * из текстового файла через --file (одно число в строке).

Для ряда чисел вычисляются: количество, сумма, минимум, максимум,
среднее арифметическое и медиана. Результат печатается в виде
выровненной таблицы.

Зависимости: только стандартная библиотека Python 3.
"""

from __future__ import annotations

import argparse
import statistics
import sys
from typing import Iterable, List

# Значения, которые считаем «пустыми» при чтении файла.
_EMPTY_MARKERS = {"", "#"}


def build_parser() -> argparse.ArgumentParser:
    """Создать и настроить парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="array_tools.py",
        description="Статистика числового ряда: count, sum, min, max, mean, median.",
        epilog="Пример: python array_tools.py 4 8 15 16 23 42",
    )
    # Числа можно передать прямо в командной строке.
    parser.add_argument(
        "numbers",
        metavar="NUMBER",
        nargs="*",
        help="числа для обработки (можно передать несколько)",
    )
    # ...или прочитать их из файла, по одному числу в строке.
    parser.add_argument(
        "-f",
        "--file",
        metavar="PATH",
        help="путь к файлу с числами (одно число в строке)",
    )
    return parser


def split_tokens(raw: str) -> List[str]:
    """Разбить строку на токены, разрешая пробелы и запятые как разделители."""
    return [token for token in raw.replace(",", " ").split() if token]


def read_numbers_from_file(path: str) -> List[str]:
    """Прочитать файл и вернуть список токенов (по одному числу в строке)."""
    tokens: List[str] = []
    # newline="" — не мешает работать с файлами в Windows- и Unix-кодировках.
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        for line in handle:
            # Комментарии и пустые строки в файле просто пропускаем.
            stripped = line.split("#", 1)[0].strip()
            if stripped in _EMPTY_MARKERS:
                continue
            tokens.extend(split_tokens(stripped))
    return tokens


def parse_numbers(tokens: Iterable[str]) -> List[float]:
    """Преобразовать токены в числа, сообщая об ошибке по-русски."""
    numbers: List[float] = []
    for token in tokens:
        # Понимаем и «4.5», и «4,5» — в лабораторных работах встречается оба варианта.
        prepared = token.strip().replace(",", ".")
        try:
            numbers.append(float(prepared))
        except ValueError:
            raise ValueError(
                f"значение «{token}» не является числом. "
                "Ожидается число вида 42, 3.14 или -0.5."
            ) from None
    return numbers


def collect_numbers(args: argparse.Namespace) -> List[float]:
    """Собрать числа из аргументов командной строки и/или файла."""
    tokens: List[str] = []

    if args.file:
        try:
            tokens.extend(read_numbers_from_file(args.file))
        except FileNotFoundError:
            raise SystemExit(f"Ошибка: файл «{args.file}» не найден.")
        except OSError as error:
            raise SystemExit(f"Ошибка: не удалось прочитать файл «{args.file}»: {error}")
        except UnicodeDecodeError:
            raise SystemExit(
                f"Ошибка: файл «{args.file}» не является текстовым файлом в кодировке UTF-8."
            )

    # Позиционные аргументы добавляются после содержимого файла.
    tokens.extend(args.numbers)
    return parse_numbers(tokens)


def compute_stats(numbers: List[float]) -> List[tuple[str, str]]:
    """Вычислить статистику ряда и вернуть пары «показатель — значение»."""
    if not numbers:
        # Пустой ввод — это ошибка пользователя, а не пустая таблица.
        raise ValueError(
            "не передано ни одного числа. Укажите числа как аргументы "
            "или используйте параметр --file."
        )

    def fmt(value: float) -> str:
        """Аккуратно отформатировать число: без лишних нулей."""
        if float(value).is_integer():
            return str(int(value))
        return f"{value:.6f}".rstrip("0").rstrip(".")

    return [
        ("Количество", str(len(numbers))),
        ("Сумма", fmt(sum(numbers))),
        ("Минимум", fmt(min(numbers))),
        ("Максимум", fmt(max(numbers))),
        ("Среднее", fmt(statistics.mean(numbers))),
        ("Медиана", fmt(statistics.median(numbers))),
    ]


def render_table(rows: List[tuple[str, str]]) -> str:
    """Нарисовать аккуратную таблицу с выравниванием по ширине колонок."""
    title_left, title_right = "Показатель", "Значение"
    width_left = max(len(title_left), *(len(left) for left, _ in rows))
    width_right = max(len(title_right), *(len(right) for _, right in rows))

    separator = f"+-{'-' * width_left}-+-{'-' * width_right}-+"
    header = f"| {title_left:<{width_left}} | {title_right:<{width_right}} |"

    lines = [separator, header, separator]
    for left, right in rows:
        lines.append(f"| {left:<{width_left}} | {right:>{width_right}} |")
    lines.append(separator)
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    """Точка входа: разобрать аргументы, посчитать статистику, напечатать таблицу."""
    # Русский текст в консоли Windows надёжнее выводить в UTF-8
    # (и в stdout, и в stderr, чтобы сообщения об ошибках не ломались).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        numbers = collect_numbers(args)
        rows = compute_stats(numbers)
    except ValueError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2

    print(render_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
