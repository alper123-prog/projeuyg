import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc # SSMS için bu şart kanki
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# DOSYA ADI: galeri_direkt.py
# SERVER ADI: DESKTOP-LOF8SSO\SQLEXPRESS

class GaleriSistemi:
    def __init__(self, root):
        self.root = root
        self.root.title("Premium Galeri - Stok Yönetimi")
        self.root.geometry("1200x850")
        
        # Tema Renkleri
        self.renkler = {
            'bg': '#0a0e27', 'fg': '#ffffff', 'accent': '#00d4ff',
            'card': '#1a1f3a', 'success': '#06ffa5', 'danger': '#ff006e'
        }
        self.root.configure(bg=self.renkler['bg'])
        
        # --- SSMS BAĞLANTISI ---
        # --- SSMS BAĞLANTISI ---
        try:
            self.conn = pyodbc.connect(
                'DRIVER={SQL Server};'
                'SERVER=DESKTOP-LOF8SSO\\SQLEXPRESS;' # Ters çizgiyi çiftledim, uyarıyı keser
                'DATABASE=GaleriDB;'
                'Trusted_Connection=yes;'
            )
            self.cursor = self.conn.cursor()
            print("Bağlantı Başarılı!")
        except Exception as e:
            messagebox.showerror("Bağlantı Hatası", f"SSMS Bağlantı Sorunu:\n{e}")
            self.root.destroy()
            return

        self.arayuz_olustur()
        self.verileri_listele()

    def arayuz_olustur(self):
        # Üst Başlık
        ust = tk.Frame(self.root, bg=self.renkler['card'], height=70)
        ust.pack(fill='x')
        tk.Label(ust, text="🏎️ GALERİ STOK TAKİP PANELİ", font=("Segoe UI", 18, "bold"), 
                 bg=self.renkler['card'], fg=self.renkler['accent']).pack(pady=15, padx=20, side='left')

        # Ana Gövde
        main = tk.Frame(self.root, bg=self.renkler['bg'])
        main.pack(fill='both', expand=True, padx=20, pady=20)

        # --- SOL FORM ---
        form = tk.Frame(main, bg=self.renkler['card'], padx=15, pady=15)
        form.pack(side='left', fill='y', padx=(0, 20))

        tk.Label(form, text="YENİ ARAÇ EKLE", font=("Segoe UI", 12, "bold"), 
                 bg=self.renkler['card'], fg=self.renkler['accent']).pack(pady=10)

        self.entries = {}
        for L in ["Marka", "Model", "Plaka", "Fiyat"]:
            tk.Label(form, text=L, bg=self.renkler['card'], fg="white").pack(anchor='w', pady=(10,0))
            e = tk.Entry(form, bg=self.renkler['bg'], fg="white", insertbackground="white", relief="flat")
            e.pack(fill='x', ipady=5)
            self.entries[L] = e

        tk.Button(form, text="✅ STOĞA EKLE", bg=self.renkler['success'], font=("Segoe UI", 10, "bold"),
                  command=self.arac_ekle, relief='flat', cursor='hand2').pack(fill='x', pady=30)

        # --- SAĞ TABLO ---
        self.tree = ttk.Treeview(main, columns=("ID", "Marka", "Model", "Plaka", "Fiyat", "Durum"), show='headings')
        for col in ("ID", "Marka", "Model", "Plaka", "Fiyat", "Durum"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor='center')
        self.tree.pack(fill='both', expand=True)

    def arac_ekle(self):
        v = {k: e.get() for k, e in self.entries.items()}
        try:
            # SSMS'deki tablo yapına göre ekleme yapıyoruz
            self.cursor.execute("""
                INSERT INTO araclar (marka, model, plaka, satis_fiyat) 
                VALUES (?, ?, ?, ?)""", (v["Marka"], v["Model"], v["Plaka"], v["Fiyat"]))
            self.conn.commit()
            self.verileri_listele()
            for e in self.entries.values(): e.delete(0, tk.END)
            messagebox.showinfo("Başarılı", "Araç SSMS veritabanına eklendi!")
        except Exception as e:
            messagebox.showerror("Hata", f"Kayıt başarısız: {e}")

    def verileri_listele(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        self.cursor.execute("SELECT id, marka, model, plaka, satis_fiyat, stok_durumu FROM araclar")
        for row in self.cursor.fetchall():
            self.tree.insert('', 'end', values=list(row))

if __name__ == "__main__":
    root = tk.Tk()
    app = GaleriSistemi(root)
    root.mainloop()