import os
import math
import csv
import zipfile
import gzip
import bz2
import lzma
from collections import Counter


INPUT_FILES = ["text1.txt", "text2.txt", "text3.txt"]
TEXTS_FOLDER = "texts"
COMPRESSED_FOLDER = "compressed_base64"
BASE64_FOLDER = "encoded_base64"
RESULTS_FOLDER = "results_base64"

BASE64_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


def ensure_folders():
    os.makedirs(COMPRESSED_FOLDER, exist_ok=True)
    os.makedirs(BASE64_FOLDER, exist_ok=True)
    os.makedirs(RESULTS_FOLDER, exist_ok=True)


def find_input_file(filename):
    if os.path.exists(filename):
        return filename

    alt_path = os.path.join(TEXTS_FOLDER, filename)
    if os.path.exists(alt_path):
        return alt_path

    return None


def get_file_size(path):
    return os.path.getsize(path)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="ascii", newline="") as f:
        f.write(text)


def manual_base64_encode(data):
    result = []

    for i in range(0, len(data), 3):
        block = data[i:i + 3]
        padding = 3 - len(block)

        if padding > 0:
            block += b"\x00" * padding

        twenty_four_bits = (block[0] << 16) | (block[1] << 8) | block[2]

        index1 = (twenty_four_bits >> 18) & 0b111111
        index2 = (twenty_four_bits >> 12) & 0b111111
        index3 = (twenty_four_bits >> 6) & 0b111111
        index4 = twenty_four_bits & 0b111111

        chars = [
            BASE64_ALPHABET[index1],
            BASE64_ALPHABET[index2],
            BASE64_ALPHABET[index3],
            BASE64_ALPHABET[index4]
        ]

        if padding == 1:
            chars[3] = "="
        elif padding == 2:
            chars[2] = "="
            chars[3] = "="

        result.extend(chars)

    return "".join(result)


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


def calculate_entropy(frequencies):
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
        "zip": output_zip,
        "gzip": output_gz,
        "bzip2": output_bz2,
        "xz": output_xz,
        "lzma_alone": output_lzma,
    }

    size_results = {method: get_file_size(path) for method, path in compression_results.items()}

    best_method = min(size_results, key=size_results.get)
    best_path = compression_results[best_method]
    best_size = size_results[best_method]

    return compression_results, size_results, best_method, best_path, best_size


def save_summary_csv(results):
    output_path = os.path.join(RESULTS_FOLDER, "base64_summary.csv")

    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "Файл",
            "Розмір оригіналу (байт)",
            "Base64 оригіналу (байт)",
            "Ентропія Base64 оригіналу (біт/символ)",
            "Кількість інформації Base64 оригіналу (біт)",
            "Кількість інформації Base64 оригіналу (байт)",
            "Найкращий метод стиснення",
            "Розмір найкращого архіву (байт)",
            "Base64 архіву (байт)",
            "Ентропія Base64 архіву (біт/символ)",
            "Кількість інформації Base64 архіву (біт)",
            "Кількість інформації Base64 архіву (байт)"
        ])

        for item in results:
            writer.writerow([
                item["file_name"],
                item["original_size"],
                item["base64_original_size"],
                f"{item['base64_original_entropy']:.10f}",
                f"{item['base64_original_info_bits']:.10f}",
                f"{item['base64_original_info_bytes']:.10f}",
                item["best_method"],
                item["best_compressed_size"],
                item["base64_compressed_size"],
                f"{item['base64_compressed_entropy']:.10f}",
                f"{item['base64_compressed_info_bits']:.10f}",
                f"{item['base64_compressed_info_bytes']:.10f}"
            ])


def save_report_txt(results):
    output_path = os.path.join(RESULTS_FOLDER, "base64_report.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        for item in results:
            f.write("=" * 70 + "\n")
            f.write(f"Файл: {item['file_name']}\n")
            f.write(f"Розмір оригіналу: {item['original_size']} байт\n")
            f.write(f"Розмір Base64 оригіналу: {item['base64_original_size']} байт\n")
            f.write(f"Ентропія Base64 оригіналу: {item['base64_original_entropy']:.10f} біт/символ\n")
            f.write(f"Кількість інформації Base64 оригіналу: {item['base64_original_info_bits']:.10f} біт\n")
            f.write(f"Кількість інформації Base64 оригіналу: {item['base64_original_info_bytes']:.10f} байт\n")
            f.write(f"Найкращий метод стиснення: {item['best_method']}\n")
            f.write(f"Розмір найкращого архіву: {item['best_compressed_size']} байт\n")
            f.write(f"Розмір Base64 архіву: {item['base64_compressed_size']} байт\n")
            f.write(f"Ентропія Base64 архіву: {item['base64_compressed_entropy']:.10f} біт/символ\n")
            f.write(f"Кількість інформації Base64 архіву: {item['base64_compressed_info_bits']:.10f} біт\n")
            f.write(f"Кількість інформації Base64 архіву: {item['base64_compressed_info_bytes']:.10f} байт\n\n")


def analyze_file(input_path):
    file_name = os.path.basename(input_path)
    base_name = os.path.splitext(file_name)[0]

    original_bytes = read_bytes(input_path)
    original_size = get_file_size(input_path)

    base64_original_text = manual_base64_encode(original_bytes)
    base64_original_path = os.path.join(BASE64_FOLDER, base_name + "_original_base64.txt")
    write_text(base64_original_path, base64_original_text)

    freq_original = calculate_symbol_frequencies(base64_original_text)
    entropy_original = calculate_entropy(freq_original)
    info_bits_original, info_bytes_original = calculate_information_amount(
        entropy_original, len(base64_original_text)
    )

    _, compressed_sizes, best_method, best_compressed_path, best_compressed_size = compress_file_all_methods(input_path)

    best_compressed_bytes = read_bytes(best_compressed_path)
    base64_compressed_text = manual_base64_encode(best_compressed_bytes)
    base64_compressed_path = os.path.join(BASE64_FOLDER, base_name + "_best_compressed_base64.txt")
    write_text(base64_compressed_path, base64_compressed_text)

    freq_compressed = calculate_symbol_frequencies(base64_compressed_text)
    entropy_compressed = calculate_entropy(freq_compressed)
    info_bits_compressed, info_bytes_compressed = calculate_information_amount(
        entropy_compressed, len(base64_compressed_text)
    )

    return {
        "file_name": file_name,
        "original_size": original_size,
        "base64_original_size": get_file_size(base64_original_path),
        "base64_original_entropy": entropy_original,
        "base64_original_info_bits": info_bits_original,
        "base64_original_info_bytes": info_bytes_original,
        "best_method": best_method,
        "best_compressed_size": best_compressed_size,
        "compressed_sizes": compressed_sizes,
        "base64_compressed_size": get_file_size(base64_compressed_path),
        "base64_compressed_entropy": entropy_compressed,
        "base64_compressed_info_bits": info_bits_compressed,
        "base64_compressed_info_bytes": info_bytes_compressed
    }


def main():
    ensure_folders()
    results = []

    for filename in INPUT_FILES:
        input_path = find_input_file(filename)

        if input_path is None:
            print(f"Файл не знайдено: {filename}")
            print("Поклади його або поруч із програмою, або в папку texts/")
            continue

        print(f"Обробка файлу: {input_path}")
        result = analyze_file(input_path)
        results.append(result)

    if not results:
        print("Немає файлів для обробки.")
        return

    save_summary_csv(results)
    save_report_txt(results)

    print("\nГотово!")
    print(f"Base64-файли: {BASE64_FOLDER}")
    print(f"Архіви для Base64-частини: {COMPRESSED_FOLDER}")
    print(f"Результати Base64: {RESULTS_FOLDER}")


if __name__ == "__main__":
    main()