import os
import math
import csv
import zipfile
import gzip
import bz2
import lzma
from collections import Counter


# =========================
# Налаштування
# =========================
INPUT_FILES = ["text1.txt", "text2.txt", "text3.txt"]
TEXTS_FOLDER = "texts"
RESULTS_FOLDER = "results"
COMPRESSED_FOLDER = "compressed"


# =========================
# Допоміжні функції
# =========================
def ensure_folders():
    os.makedirs(RESULTS_FOLDER, exist_ok=True)
    os.makedirs(COMPRESSED_FOLDER, exist_ok=True)


def find_input_file(filename):
    if os.path.exists(filename):
        return filename

    alt_path = os.path.join(TEXTS_FOLDER, filename)
    if os.path.exists(alt_path):
        return alt_path

    return None


def read_text_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def get_file_size(path):
    return os.path.getsize(path)


def calculate_symbol_frequencies(text):
    total = len(text)
    counter = Counter(text)

    frequencies = {}
    for symbol, count in counter.items():
        frequencies[symbol] = {
            "count": count,
            "probability": count / total if total > 0 else 0
        }

    return frequencies


def calculate_entropy_from_frequencies(frequencies):
    entropy = 0.0
    for data in frequencies.values():
        p = data["probability"]
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


def calculate_information_amount(entropy, text_length):
    bits = entropy * text_length
    bytes_value = bits / 8
    return bits, bytes_value


def calculate_trigram_entropy(text):
    if len(text) < 3:
        return 0.0, 0, 0.0, 0.0

    trigrams = [text[i:i + 3] for i in range(len(text) - 2)]
    total_trigrams = len(trigrams)
    trigram_counter = Counter(trigrams)

    # Ентропія триграм
    trigram_entropy = 0.0
    for count in trigram_counter.values():
        p = count / total_trigrams
        trigram_entropy -= p * math.log2(p)

    # Кількість інформації на 1 символ через триграми
    # Ділимо на 3, бо одна триграма містить 3 символи
    entropy_per_symbol = trigram_entropy / 3

    # Оцінка кількості інформації для всього тексту
    info_bits = entropy_per_symbol * len(text)
    info_bytes = info_bits / 8

    return trigram_entropy, total_trigrams, info_bits, info_bytes


def save_frequencies_to_csv(filename, frequencies):
    path = os.path.join(RESULTS_FOLDER, filename)

    sorted_items = sorted(
        frequencies.items(),
        key=lambda item: item[1]["count"],
        reverse=True
    )

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Символ", "Кількість", "Ймовірність"])

        for symbol, data in sorted_items:
            printable_symbol = make_symbol_printable(symbol)
            writer.writerow([
                printable_symbol,
                data["count"],
                f"{data['probability']:.10f}"
            ])


def make_symbol_printable(symbol):
    if symbol == " ":
        return "[ПРОБІЛ]"
    if symbol == "\n":
        return "[НОВИЙ_РЯДОК]"
    if symbol == "\t":
        return "[TAB]"
    return symbol


# =========================
# Стиснення файлів
# =========================
def compress_zip(input_path, output_path):
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(input_path, arcname=os.path.basename(input_path))


def compress_gzip(input_path, output_path):
    with open(input_path, "rb") as f_in:
        with gzip.open(output_path, "wb") as f_out:
            f_out.write(f_in.read())


def compress_bz2(input_path, output_path):
    with open(input_path, "rb") as f_in:
        data = f_in.read()

    compressed_data = bz2.compress(data)

    with open(output_path, "wb") as f_out:
        f_out.write(compressed_data)


def compress_xz(input_path, output_path):
    with open(input_path, "rb") as f_in:
        data = f_in.read()

    compressed_data = lzma.compress(data, format=lzma.FORMAT_XZ)

    with open(output_path, "wb") as f_out:
        f_out.write(compressed_data)


def compress_lzma_alone(input_path, output_path):
    with open(input_path, "rb") as f_in:
        data = f_in.read()

    compressed_data = lzma.compress(data, format=lzma.FORMAT_ALONE)

    with open(output_path, "wb") as f_out:
        f_out.write(compressed_data)


def compress_file_all_methods(input_path):
    base_name = os.path.splitext(os.path.basename(input_path))[0]

    output_zip = os.path.join(COMPRESSED_FOLDER, base_name + ".zip")
    output_gz = os.path.join(COMPRESSED_FOLDER, base_name + ".gz")
    output_bz2 = os.path.join(COMPRESSED_FOLDER, base_name + ".bz2")
    output_xz = os.path.join(COMPRESSED_FOLDER, base_name + ".xz")
    output_lzma = os.path.join(COMPRESSED_FOLDER, base_name + ".lzma")

    compress_zip(input_path, output_zip)
    compress_gzip(input_path, output_gz)
    compress_bz2(input_path, output_bz2)
    compress_xz(input_path, output_xz)
    compress_lzma_alone(input_path, output_lzma)

    compression_results = {
        "zip": get_file_size(output_zip),
        "gzip": get_file_size(output_gz),
        "bzip2": get_file_size(output_bz2),
        "xz": get_file_size(output_xz),
        "lzma_alone": get_file_size(output_lzma),
    }

    best_method = min(compression_results, key=compression_results.get)
    best_size = compression_results[best_method]

    return compression_results, best_method, best_size


# =========================
# Збереження результатів
# =========================
def save_summary_csv(results):
    path = os.path.join(RESULTS_FOLDER, "summary.csv")

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")

        writer.writerow([
            "Файл",
            "Кількість символів",
            "Ентропія за символами (біт/символ)",
            "Кількість інформації за символами (біт)",
            "Кількість інформації за символами (байт)",
            "Ентропія триграм",
            "Кількість інформації за триграмами (біт)",
            "Кількість інформації за триграмами (байт)",
            "Розмір файлу (байт)",
            "ZIP (байт)",
            "GZIP (байт)",
            "BZIP2 (байт)",
            "XZ (байт)",
            "LZMA_ALONE (байт)",
            "Найкращий метод",
            "Найменший розмір (байт)"
        ])

        for item in results:
            writer.writerow([
                item["file_name"],
                item["text_length"],
                f"{item['symbol_entropy']:.10f}",
                f"{item['symbol_info_bits']:.10f}",
                f"{item['symbol_info_bytes']:.10f}",
                f"{item['trigram_entropy']:.10f}",
                f"{item['trigram_info_bits']:.10f}",
                f"{item['trigram_info_bytes']:.10f}",
                item["real_file_size"],
                item["compressed_sizes"]["zip"],
                item["compressed_sizes"]["gzip"],
                item["compressed_sizes"]["bzip2"],
                item["compressed_sizes"]["xz"],
                item["compressed_sizes"]["lzma_alone"],
                item["best_method"],
                item["best_size"]
            ])


def save_report_txt(results):
    path = os.path.join(RESULTS_FOLDER, "report.txt")

    with open(path, "w", encoding="utf-8") as f:
        for item in results:
            f.write("=" * 70 + "\n")
            f.write(f"Файл: {item['file_name']}\n")
            f.write(f"Кількість символів: {item['text_length']}\n")
            f.write(f"Ентропія за символами: {item['symbol_entropy']:.10f} біт/символ\n")
            f.write(f"Кількість інформації за символами: {item['symbol_info_bits']:.10f} біт\n")
            f.write(f"Кількість інформації за символами: {item['symbol_info_bytes']:.10f} байт\n")
            f.write(f"Ентропія триграм: {item['trigram_entropy']:.10f}\n")
            f.write(f"Кількість інформації за триграмами: {item['trigram_info_bits']:.10f} біт\n")
            f.write(f"Кількість інформації за триграмами: {item['trigram_info_bytes']:.10f} байт\n")
            f.write(f"Реальний розмір файлу: {item['real_file_size']} байт\n")
            f.write("Розміри після стиснення:\n")
            f.write(f"  ZIP: {item['compressed_sizes']['zip']} байт\n")
            f.write(f"  GZIP: {item['compressed_sizes']['gzip']} байт\n")
            f.write(f"  BZIP2: {item['compressed_sizes']['bzip2']} байт\n")
            f.write(f"  XZ: {item['compressed_sizes']['xz']} байт\n")
            f.write(f"  LZMA_ALONE: {item['compressed_sizes']['lzma_alone']} байт\n")
            f.write(f"Найкращий метод: {item['best_method']}\n")
            f.write(f"Найменший розмір: {item['best_size']} байт\n\n")


# =========================
# Основна логіка
# =========================
def analyze_file(input_path):
    file_name = os.path.basename(input_path)
    text = read_text_file(input_path)
    real_file_size = get_file_size(input_path)

    frequencies = calculate_symbol_frequencies(text)
    symbol_entropy = calculate_entropy_from_frequencies(frequencies)
    symbol_info_bits, symbol_info_bytes = calculate_information_amount(symbol_entropy, len(text))

    trigram_entropy, total_trigrams, trigram_info_bits, trigram_info_bytes = calculate_trigram_entropy(text)

    compression_results, best_method, best_size = compress_file_all_methods(input_path)

    freq_csv_name = f"frequencies_{os.path.splitext(file_name)[0]}.csv"
    save_frequencies_to_csv(freq_csv_name, frequencies)

    return {
        "file_name": file_name,
        "text_length": len(text),
        "symbol_entropy": symbol_entropy,
        "symbol_info_bits": symbol_info_bits,
        "symbol_info_bytes": symbol_info_bytes,
        "trigram_entropy": trigram_entropy,
        "total_trigrams": total_trigrams,
        "trigram_info_bits": trigram_info_bits,
        "trigram_info_bytes": trigram_info_bytes,
        "real_file_size": real_file_size,
        "compressed_sizes": compression_results,
        "best_method": best_method,
        "best_size": best_size
    }


def main():
    ensure_folders()

    results = []

    for filename in INPUT_FILES:
        input_path = find_input_file(filename)

        if input_path is None:
            print(f"Файл не знайдено: {filename}")
            print("Поклади його або поруч із main.py, або в папку texts/")
            continue

        print(f"Обробка файлу: {input_path}")
        result = analyze_file(input_path)
        results.append(result)

    if not results:
        print("Немає жодного файлу для обробки.")
        return

    save_summary_csv(results)
    save_report_txt(results)

    print("\nГотово!")
    print(f"Результати збережено в папці: {RESULTS_FOLDER}")
    print(f"Стиснені файли збережено в папці: {COMPRESSED_FOLDER}")


if __name__ == "__main__":
    main()