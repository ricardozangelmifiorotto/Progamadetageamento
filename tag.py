import tkinter as tk
from tkinter import messagebox
import time
import csv
import os
import webbrowser
import xml.etree.ElementTree as ET

class HudlCronometro:
    def __init__(self, master):
        self.master = master
        master.title("HUDL Cronômetro e Log")
        master.geometry("500x650")
        master.configure(bg="#20232a")

        self.running = False
        self.start_time = 0
        self.elapsed_time = 0
        self.output_file = "hudl_log.csv"
        self.xml_file = "hudl_log.xml"

        # Lista de ações
        self.actions = [
            ("Organização Of", "1", "#4caf50"),
            ("Organização Def", "2", "#2196f3"),
            ("Transição Of", "3", "#ffc107"),
            ("Transição Def", "4", "#9c27b0"),
            ("Finalização", "5", "#e91e63"),
            ("Finalização Sofrida", "6", "#f44336"),
            ("Escanteio ECSB", "7", "#00bcd4"),
            ("Escanteio Adv", "8", "#8bc34a"),
        ]

        # Cronômetro
        self.time_label = tk.Label(master, text="00:00", fg="#61dafb", bg="#20232a", font=("Consolas", 36))
        self.time_label.pack(pady=30)

        # Botões de controle
        controls = tk.Frame(master, bg="#20232a")
        controls.pack()

        tk.Button(controls, text="▶️ Iniciar", command=self.start_timer, bg="#21ba45", fg="white", width=10).grid(row=0, column=0, padx=5)
        tk.Button(controls, text="⏸ Pausar", command=self.pause_timer, bg="#f2711c", fg="white", width=10).grid(row=0, column=1, padx=5)
        tk.Button(controls, text="⏹ Zerar Tempo", command=self.reset_timer, bg="#db2828", fg="white", width=12).grid(row=0, column=2, padx=5)
        tk.Button(controls, text="🗑 Zerar Log", command=self.clear_log, bg="#ff5722", fg="white", width=12).grid(row=1, column=0, columnspan=1, pady=10)
        tk.Button(controls, text="📤 Exportar CSV", command=self.export_log_csv, bg="#a333c8", fg="white", width=12).grid(row=1, column=1, pady=10)
        tk.Button(controls, text="📤 Exportar XML", command=self.export_log_xml, bg="#00bcd4", fg="white", width=12).grid(row=1, column=2, pady=10)

        # Botões de ações
        for name, key, color in self.actions:
            btn = tk.Button(master, text=f"{key} - {name}", bg=color, fg="white", width=25,
                            command=lambda n=name: self.log_action(n))
            btn.pack(pady=3)
            master.bind(f"<KeyPress-{key}>", lambda e, n=name: self.log_action(n))

        # Inicializa arquivo CSV se não existir
        if not os.path.exists(self.output_file):
            with open(self.output_file, "w", newline="") as f:
                csv.writer(f).writerow(["Tempo", "Ação"])

        self.logs = []  # armazena ações em memória
        self.update_timer()

    # ===== CRONÔMETRO =====
    def start_timer(self):
        if not self.running:
            self.running = True
            self.start_time = time.time() - self.elapsed_time

    def pause_timer(self):
        if self.running:
            self.running = False
            self.elapsed_time = time.time() - self.start_time

    def reset_timer(self):
        self.running = False
        self.elapsed_time = 0
        self.time_label.config(text="00:00")

    def update_timer(self):
        if self.running:
            self.elapsed_time = time.time() - self.start_time
        mins, secs = divmod(int(self.elapsed_time), 60)
        self.time_label.config(text=f"{mins:02}:{secs:02}")
        self.master.after(100, self.update_timer)

    # ===== LOG DE AÇÕES =====
    def get_current_time(self):
        mins, secs = divmod(int(self.elapsed_time), 60)
        return f"{mins:02}:{secs:02}"

    def log_action(self, name):
        tempo = self.get_current_time()
        print(f"[{tempo}] {name}")
        self.logs.append((tempo, name))
        # Atualiza CSV imediatamente
        with open(self.output_file, "a", newline="") as f:
            csv.writer(f).writerow([tempo, name])
        self.time_label.config(text=f"{tempo} ⏺ {name}")

    # ===== EXPORTAÇÃO =====
    def export_log_csv(self):
        if os.path.exists(self.output_file):
            webbrowser.open(os.path.abspath(self.output_file))
        else:
            messagebox.showwarning("Aviso", "Nenhum log encontrado para exportar.")

    def export_log_xml(self):
        if not self.logs:
            messagebox.showwarning("Aviso", "Nenhum log para exportar.")
            return

        root = ET.Element("Actions")
        for tempo, name in self.logs:
            action = ET.SubElement(root, "Action")
            ET.SubElement(action, "Time").text = tempo
            ET.SubElement(action, "Name").text = name

        tree = ET.ElementTree(root)
        tree.write(self.xml_file, encoding="utf-8", xml_declaration=True)
        webbrowser.open(os.path.abspath(self.xml_file))

    def clear_log(self):
        self.logs.clear()
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        if os.path.exists(self.xml_file):
            os.remove(self.xml_file)
        # Cria CSV vazio
        with open(self.output_file, "w", newline="") as f:
            csv.writer(f).writerow(["Tempo", "Ação"])
        messagebox.showinfo("Info", "Logs CSV e XML foram zerados.")

# ===== EXECUÇÃO =====
if __name__ == "__main__":
    root = tk.Tk()
    app = HudlCronometro(root)
    root.mainloop()
