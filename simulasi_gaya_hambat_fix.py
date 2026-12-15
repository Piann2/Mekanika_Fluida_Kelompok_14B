
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import subprocess
import shutil
import os
import sys

# ============================================================
# 1. PARAMETER MODEL
# ============================================================

RHO = 1.225          # Massa jenis udara (kg/m3)
CD = 1.2             # Koefisien hambat (asumsi)
LENGTH = 0.87        # Panjang bilah (m)

DEFAULT_SPEEDS = "5, 7, 10"
DEFAULT_WIDTHS = "8, 10, 12"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "hasil_gaya_hambat"
OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================
# 2. MEMBACA INPUT VARIASI
# ============================================================

def parse_variations(text, name, unit):

    try:
        values = [
            float(x.strip())
            for x in text.split(",")
            if x.strip()
        ]
    except ValueError:
        raise ValueError(
            f"Input {name} harus berupa angka yang dipisahkan koma."
        )

    # Menghilangkan nilai duplikat
    values = sorted(set(values))

    if len(values) < 3:
        raise ValueError(
            f"Masukkan minimal 3 variasi {name}."
        )

    if len(values) > 8:
        raise ValueError(
            f"Maksimal 8 variasi {name}."
        )

    if any(x <= 0 for x in values):
        raise ValueError(
            f"Semua nilai {name} harus lebih besar dari nol."
        )

    return values


# ============================================================
# 3. MODEL MATEMATIKA GAYA HAMBAT
# ============================================================

def calculate_drag(speed, width_cm):

    width_m = width_cm / 100.0

    # Luas proyeksi bilah persegi panjang
    area = width_m * LENGTH

    # Persamaan gaya hambat
    drag = 0.5 * RHO * CD * area * speed**2

    return area, drag


# ============================================================
# 4. MENCARI GNUPLOT
# ============================================================

def find_gnuplot():

    exe = shutil.which("gnuplot")

    if exe:
        return exe

    # Lokasi instalasi umum pada Windows
    possible_paths = [
        Path(r"C:\Program Files\gnuplot\bin\gnuplot.exe"),
        Path(r"C:\Program Files (x86)\gnuplot\bin\gnuplot.exe")
    ]

    for path in possible_paths:

        if path.exists():
            return str(path)

    return None


# ============================================================
# 5. FORMAT PATH UNTUK GNUPLOT
# ============================================================

def gp_quote(path):

    path_text = str(path.resolve())
    path_text = path_text.replace("\\", "/")
    path_text = path_text.replace('"', '\\"')

    return f'"{path_text}"'


# ============================================================
# 6. MEMBUAT DATA GRAFIK 1
# KECEPATAN ANGIN vs GAYA HAMBAT
# ============================================================

def generate_graph1_data(speeds, widths):

    file_path = OUTPUT_DIR / "grafik1_data.dat"

    with open(file_path, "w", encoding="utf-8") as file:

        for speed in speeds:

            row = [f"{speed:.6f}"]

            for width in widths:

                _, drag = calculate_drag(speed, width)

                row.append(f"{drag:.8f}")

            file.write(" ".join(row) + "\n")

    return file_path


# ============================================================
# 7. MEMBUAT DATA GRAFIK 2
# LEBAR BILAH vs GAYA HAMBAT
# ============================================================

def generate_graph2_data(speeds, widths):

    file_path = OUTPUT_DIR / "grafik2_data.dat"

    with open(file_path, "w", encoding="utf-8") as file:

        for width in widths:

            row = [f"{width:.6f}"]

            for speed in speeds:

                _, drag = calculate_drag(speed, width)

                row.append(f"{drag:.8f}")

            file.write(" ".join(row) + "\n")

    return file_path


# ============================================================
# 8. MEMBUAT DATA CSV UNTUK SEMUA KOMBINASI
# ============================================================

def generate_csv(speeds, widths):

    file_path = OUTPUT_DIR / "hasil_simulasi.csv"

    with open(file_path, "w", encoding="utf-8") as file:

        file.write(
            "Kecepatan_Angin_m_s,"
            "Lebar_Bilah_cm,"
            "Luas_Proyeksi_m2,"
            "Gaya_Hambat_N\n"
        )

        for speed in speeds:

            for width in widths:

                area, drag = calculate_drag(speed, width)

                file.write(
                    f"{speed:.6f},"
                    f"{width:.6f},"
                    f"{area:.8f},"
                    f"{drag:.8f}\n"
                )

    return file_path


# ============================================================
# 9. MEMBUAT SCRIPT GRAFIK 1
# ============================================================

def create_graph1_script(data_file, speeds, widths, terminal):

    data_path = gp_quote(data_file)

    png_path = OUTPUT_DIR / "Grafik_1_Kecepatan_Angin.png"

    commands = []

    for i, width in enumerate(widths, start=2):

        commands.append(
            f'{data_path} using 1:{i} '
            f'with linespoints lw 2 pt {i+4} '
            f'title "Lebar {width:g} cm"'
        )

    plot_command = "plot " + ", \\\n    ".join(commands)

    script = f"""
set terminal {terminal} size 1400,850 enhanced font "Arial,12"
set output {gp_quote(png_path)}

set title "Hubungan Kecepatan Angin terhadap Gaya Hambat"
set xlabel "Kecepatan Angin (m/s)"
set ylabel "Gaya Hambat (N)"

set grid
set key outside right
set border linewidth 1.2

set xtics
set xrange [*:*]

{plot_command}

unset output
"""

    script_path = OUTPUT_DIR / "grafik1.gnuplot"

    script_path.write_text(
        script,
        encoding="utf-8"
    )

    return script_path, png_path


# ============================================================
# 10. MEMBUAT SCRIPT GRAFIK 2
# ============================================================

def create_graph2_script(data_file, speeds, widths, terminal):

    data_path = gp_quote(data_file)

    png_path = OUTPUT_DIR / "Grafik_2_Lebar_Bilah.png"

    commands = []

    for i, speed in enumerate(speeds, start=2):

        commands.append(
            f'{data_path} using 1:{i} '
            f'with linespoints lw 2 pt {i+4} '
            f'title "Angin {speed:g} m/s"'
        )

    plot_command = "plot " + ", \\\n    ".join(commands)

    script = f"""
set terminal {terminal} size 1400,850 enhanced font "Arial,12"
set output {gp_quote(png_path)}

set title "Hubungan Lebar Bilah terhadap Gaya Hambat"
set xlabel "Lebar Bilah (cm)"
set ylabel "Gaya Hambat (N)"

set grid
set key outside right
set border linewidth 1.2

set xtics
set xrange [*:*]

{plot_command}

unset output
"""

    script_path = OUTPUT_DIR / "grafik2.gnuplot"

    script_path.write_text(
        script,
        encoding="utf-8"
    )

    return script_path, png_path


# ============================================================
# 11. MENJALANKAN GNUPLOT DAN MEMBUAT PNG
# ============================================================

def run_gnuplot(script_path, png_path, exe):

    terminal_options = [
        'pngcairo size 1400,850 enhanced font "Arial,12"',
        "png size 1400,850"
    ]

    last_error = ""

    for terminal in terminal_options:

        script_text = script_path.read_text(
            encoding="utf-8"
        )

        lines = script_text.splitlines()

        # Mengganti terminal pada baris pertama
        lines[0] = f"set terminal {terminal}"

        script_path.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

        result = subprocess.run(
            [exe, str(script_path)],
            cwd=str(OUTPUT_DIR),
            capture_output=True,
            text=True,
            timeout=30
        )

        last_error = (
            (result.stdout or "")
            + "\n"
            + (result.stderr or "")
        )

        if (
            result.returncode == 0
            and png_path.exists()
            and png_path.stat().st_size > 0
        ):

            return

    log_path = script_path.with_suffix(".log")

    log_path.write_text(
        last_error,
        encoding="utf-8",
        errors="replace"
    )

    raise RuntimeError(
        f"Gagal membuat grafik: {png_path.name}\n\n"
        f"Pesan GNUplot:\n{last_error}\n\n"
        f"Log: {log_path}"
    )


# ============================================================
# 12. MEMBUKA HASIL GRAFIK
# ============================================================

def open_image(path):

    if sys.platform.startswith("win"):

        os.startfile(str(path))

    elif sys.platform == "darwin":

        subprocess.Popen(["open", str(path)])

    else:

        subprocess.Popen(["xdg-open", str(path)])


# ============================================================
# 13. MENJALANKAN SELURUH SIMULASI
# ============================================================

def run_simulation():

    try:

        # Membaca dua box input
        speeds = parse_variations(
            speed_entry.get(),
            "kecepatan angin",
            "m/s"
        )

        widths = parse_variations(
            width_entry.get(),
            "lebar bilah",
            "cm"
        )

        # Memastikan GNUplot tersedia
        exe = find_gnuplot()

        if exe is None:

            raise RuntimeError(
                "GNUplot tidak ditemukan.\n"
                "Periksa instalasi dan PATH GNUplot."
            )

        # Membuat data
        data1 = generate_graph1_data(speeds, widths)
        data2 = generate_graph2_data(speeds, widths)

        csv_file = generate_csv(speeds, widths)

        # Membuat script
        script1, png1 = create_graph1_script(
            data1, speeds, widths, "pngcairo"
        )

        script2, png2 = create_graph2_script(
            data2, speeds, widths, "pngcairo"
        )

        # Menjalankan dua grafik GNUplot
        run_gnuplot(script1, png1, exe)
        run_gnuplot(script2, png2, exe)

        # Menampilkan ringkasan sembilan kombinasi
        update_results(speeds, widths)

        # Membuka hanya dua grafik
        open_image(png1)
        open_image(png2)

        status_var.set(
            f"Berhasil! {len(speeds) * len(widths)} kombinasi "
            "dan 2 grafik telah dibuat."
        )

        messagebox.showinfo(
            "Simulasi Berhasil",
            "Simulasi gaya hambat selesai.\n\n"
            "Dua grafik GNUplot berhasil dibuat:\n"
            "1. Kecepatan angin vs gaya hambat\n"
            "2. Lebar bilah vs gaya hambat\n\n"
            f"Data CSV:\n{csv_file}\n\n"
            f"Folder hasil:\n{OUTPUT_DIR}"
        )

    except Exception as error:

        status_var.set("Simulasi gagal.")

        messagebox.showerror(
            "Kesalahan Simulasi",
            str(error)
        )


# ============================================================
# 14. MENAMPILKAN HASIL DALAM GUI
# ============================================================

def update_results(speeds, widths):

    for item in result_table.get_children():

        result_table.delete(item)

    results = []

    for speed in speeds:

        for width in widths:

            area, drag = calculate_drag(speed, width)

            results.append(drag)

            result_table.insert(
                "",
                "end",
                values=(
                    f"{speed:g}",
                    f"{width:g}",
                    f"{area:.5f}",
                    f"{drag:.5f}"
                )
            )

    if results:

        summary_var.set(
            f"Jumlah kombinasi: {len(results)} | "
            f"Gaya hambat maksimum: {max(results):.5f} N"
        )


# ============================================================
# 15. RESET GUI
# ============================================================

def reset_input():

    speed_entry.delete(0, tk.END)
    speed_entry.insert(0, DEFAULT_SPEEDS)

    width_entry.delete(0, tk.END)
    width_entry.insert(0, DEFAULT_WIDTHS)

    for item in result_table.get_children():

        result_table.delete(item)

    summary_var.set("Belum ada hasil simulasi.")

    status_var.set("Masukkan variasi parameter.")


# ============================================================
# 16. DESAIN GUI TKINTER
# ============================================================

root = tk.Tk()

root.title("Simulasi Gaya Hambat Bilah HAWT")

root.geometry("850x690")

root.resizable(False, False)

style = ttk.Style()

style.theme_use("clam")

main = ttk.Frame(
    root,
    padding=20
)

main.pack(
    fill="both",
    expand=True
)


# HEADER

ttk.Label(
    main,
    text="SIMULASI GAYA HAMBAT BILAH HAWT",
    font=("Arial", 18, "bold")
).pack(pady=5)

ttk.Label(
    main,
    text="Analisis Pengaruh Kecepatan Angin dan Lebar Bilah",
    font=("Arial", 10)
).pack(pady=(0, 18))


# DUA BOX INPUT

input_frame = ttk.LabelFrame(
    main,
    text="Variasi Parameter Penelitian",
    padding=15
)

input_frame.pack(
    fill="x",
    pady=5
)


# BOX KECEPATAN ANGIN

ttk.Label(
    input_frame,
    text="Kecepatan Angin (m/s)",
    font=("Arial", 10, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

speed_entry = ttk.Entry(
    input_frame,
    width=40,
    font=("Arial", 11)
)

speed_entry.grid(
    row=0,
    column=1,
    sticky="ew",
    padx=10,
    pady=10
)

speed_entry.insert(
    0,
    DEFAULT_SPEEDS
)


# BOX LEBAR BILAH

ttk.Label(
    input_frame,
    text="Lebar Bilah (cm)",
    font=("Arial", 10, "bold")
).grid(
    row=1,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

width_entry = ttk.Entry(
    input_frame,
    width=40,
    font=("Arial", 11)
)

width_entry.grid(
    row=1,
    column=1,
    sticky="ew",
    padx=10,
    pady=10
)

width_entry.insert(
    0,
    DEFAULT_WIDTHS
)

input_frame.columnconfigure(
    1,
    weight=1
)


ttk.Label(
    input_frame,
    text="Pisahkan setiap variasi dengan tanda koma.",
    font=("Arial", 9, "italic")
).grid(
    row=2,
    column=0,
    columnspan=2,
    sticky="w",
    padx=10,
    pady=5
)


# TOMBOL SIMULASI

button_frame = ttk.Frame(main)

button_frame.pack(
    fill="x",
    pady=12
)

ttk.Button(
    button_frame,
    text="JALANKAN SIMULASI DAN TAMPILKAN 2 GRAFIK",
    command=run_simulation
).pack(
    side="left",
    padx=5
)

ttk.Button(
    button_frame,
    text="RESET",
    command=reset_input
).pack(
    side="left",
    padx=5
)


# PARAMETER TETAP

parameter_frame = ttk.LabelFrame(
    main,
    text="Parameter Tetap Model",
    padding=12
)

parameter_frame.pack(
    fill="x",
    pady=5
)

ttk.Label(
    parameter_frame,
    text=(
        f"Massa jenis udara = {RHO} kg/m³\n"
        f"Koefisien hambat = {CD}\n"
        f"Panjang bilah = {LENGTH} m\n"
        "Luas proyeksi = lebar bilah × panjang bilah"
    ),
    justify="left",
    font=("Arial", 9)
).pack(
    anchor="w"
)


# TABEL HASIL

table_frame = ttk.LabelFrame(
    main,
    text="Hasil Kombinasi Simulasi",
    padding=10
)

table_frame.pack(
    fill="both",
    expand=True,
    pady=10
)

columns = (
    "speed",
    "width",
    "area",
    "drag"
)

result_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=9
)

result_table.heading(
    "speed",
    text="Kecepatan Angin (m/s)"
)

result_table.heading(
    "width",
    text="Lebar Bilah (cm)"
)

result_table.heading(
    "area",
    text="Luas Proyeksi (m²)"
)

result_table.heading(
    "drag",
    text="Gaya Hambat (N)"
)

result_table.column(
    "speed",
    width=180,
    anchor="center"
)

result_table.column(
    "width",
    width=150,
    anchor="center"
)

result_table.column(
    "area",
    width=180,
    anchor="center"
)

result_table.column(
    "drag",
    width=180,
    anchor="center"
)

result_table.pack(
    fill="both",
    expand=True
)


# RINGKASAN

summary_var = tk.StringVar(
    value="Belum ada hasil simulasi."
)

ttk.Label(
    main,
    textvariable=summary_var,
    font=("Arial", 10, "bold")
).pack(
    anchor="w",
    pady=5
)


# STATUS

status_var = tk.StringVar(
    value="Siap menjalankan simulasi."
)

ttk.Label(
    main,
    textvariable=status_var,
    font=("Arial", 9, "italic")
).pack(
    anchor="w",
    pady=3
)


# MENJALANKAN GUI

root.mainloop()
