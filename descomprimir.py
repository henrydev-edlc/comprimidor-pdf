import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import threading
import shutil
import platform

# --- Detectar Ghostscript automáticamente ---
def find_ghostscript():
    # Busca en PATH primero
    gs_exe = shutil.which("gswin64c") or shutil.which("gs") or shutil.which("gswin32c")

    # Si no está, intenta rutas comunes
    if not gs_exe and platform.system() == "Windows":
        posibles = [
            r"C:\Program Files\gs\gs10.03.0\bin\gswin64c.exe",
            r"C:\Program Files\gs\gs10.02.1\bin\gswin64c.exe",
            r"C:\Program Files\gs\gs10.01.2\bin\gswin64c.exe",
        ]
        for ruta in posibles:
            if os.path.exists(ruta):
                gs_exe = ruta
                break

    return gs_exe


# --- Función para comprimir PDF ---
def compress_pdf(input_path, output_path, quality):
    gs_path = find_ghostscript()
    if not gs_path:
        messagebox.showerror(
            "Ghostscript no encontrado",
            "No se pudo encontrar Ghostscript en tu sistema.\n\n"
            "➡ Instálalo desde:\nhttps://ghostscript.com/releases/gsdnld.html\n\n"
            "Luego reinicia este programa."
        )
        return False

    # Configuraciones Ghostscript
    quality_settings = {
        "Baja (screen)": "/screen",
        "Media (ebook)": "/ebook",
        "Alta (printer)": "/printer",
        "Muy Alta (prepress)": "/prepress"
    }

    setting = quality_settings.get(quality, "/ebook")

    cmd = [
        gs_path,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={setting}",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={output_path}",
        input_path
    ]

    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print("Error:", e)
        return False


# --- Lógica de interfaz ---
def select_pdf():
    file_path = filedialog.askopenfilename(
        title="Selecciona un archivo PDF",
        filetypes=[("Archivos PDF", "*.pdf")]
    )
    if file_path:
        entry_input.delete(0, tk.END)
        entry_input.insert(0, file_path)


def start_compression():
    input_path = entry_input.get()
    if not input_path or not os.path.exists(input_path):
        messagebox.showwarning("Atención", "Selecciona un archivo PDF válido.")
        return

    output_path = filedialog.asksaveasfilename(
        title="Guardar PDF comprimido como",
        defaultextension=".pdf",
        filetypes=[("Archivos PDF", "*.pdf")]
    )

    if not output_path:
        return

    quality = combo_quality.get()

    lbl_status.config(text="🔄 Comprimiendo, por favor espera...", fg="#0066cc")
    btn_compress.config(state="disabled")

    def process():
        success = compress_pdf(input_path, output_path, quality)
        btn_compress.config(state="normal")

        if success and os.path.exists(output_path):
            input_size = os.path.getsize(input_path) / 1024
            output_size = os.path.getsize(output_path) / 1024
            reduction = 100 - (output_size / input_size * 100)
            lbl_status.config(
                text=f"✅ Compresión exitosa\nReducido {reduction:.1f}% ({input_size:.1f} KB → {output_size:.1f} KB)",
                fg="#008000"
            )
            messagebox.showinfo("✅ Compresión exitosa\nReducido {reduction:.1f}% ({input_size:.1f} KB → {output_size:.1f} KB)",
                fg="#008000")
        else:
            lbl_status.config(text="❌ Error al comprimir el PDF.", fg="red")
            messagebox.showerror("Error", "Ocurrió un problema al comprimir el PDF 😢")

    threading.Thread(target=process).start()


# --- Interfaz gráfica profesional ---
root = tk.Tk()
root.title("Comprimir PDF - Artesanías Chiapanecas")
root.geometry("520x350")
root.configure(bg="#f7f2ef")
root.resizable(False, False)

# --- Encabezado ---
lbl_title = tk.Label(root, text="📄 Compresor de PDF", font=("Segoe UI", 20, "bold"), bg="#f7f2ef", fg="#7c2d12")
lbl_title.pack(pady=15)

frame = tk.Frame(root, bg="#ffffff", padx=25, pady=25, relief="solid", bd=1)
frame.pack(padx=20, pady=5)

lbl_input = tk.Label(frame, text="Archivo PDF:", bg="#ffffff", font=("Segoe UI", 10))
lbl_input.grid(row=0, column=0, sticky="w")

entry_input = tk.Entry(frame, width=40, font=("Segoe UI", 10))
entry_input.grid(row=1, column=0, pady=5, padx=5)

btn_browse = tk.Button(frame, text="📂 Buscar", command=select_pdf, bg="#7c2d12", fg="white", font=("Segoe UI", 10, "bold"))
btn_browse.grid(row=1, column=1, padx=5)

lbl_quality = tk.Label(frame, text="Calidad:", bg="#ffffff", font=("Segoe UI", 10))
lbl_quality.grid(row=2, column=0, sticky="w", pady=(10, 0))

combo_quality = tk.StringVar(value="Media (ebook)")
option_menu = tk.OptionMenu(frame, combo_quality, "Baja (screen)", "Media (ebook)", "Alta (printer)", "Muy Alta (prepress)")
option_menu.config(width=20, font=("Segoe UI", 10))
option_menu.grid(row=3, column=0, pady=5, sticky="w")

btn_compress = tk.Button(root, text="⚙️ Comprimir PDF", command=start_compression,
                         bg="#c2410c", fg="white", font=("Segoe UI", 12, "bold"), width=20)
btn_compress.pack(pady=15)

lbl_status = tk.Label(root, text="", bg="#f7f2ef", font=("Segoe UI", 10))
lbl_status.pack(pady=10)

footer = tk.Label(root, text="© 2025 Artesanías Chiapanecas", bg="#f7f2ef", fg="#7c2d12", font=("Segoe UI", 9, "italic"))
footer.pack(side="bottom", pady=8)

root.mainloop()
