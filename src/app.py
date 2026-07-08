# app.py

import customtkinter as ctk
from tkinter import ttk
import tkinter.messagebox as messagebox
import gestion_stock as gs
import database
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")

class App(ctk.CTk):
    
    def __init__(self):
        super().__init__()

        self.title("Gestion de Stock")
        self.geometry("1100x700")
        
        database.creer_base_de_donnees()
        
        self.selected_entree_id = None
        self.selected_sortie_id = None
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.navigation_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.navigation_frame.grid(row=0, column=0, sticky="nsew")
        
        navigation_label = ctk.CTkLabel(self.navigation_frame, text="MENU PRINCIPAL", font=ctk.CTkFont(size=20, weight="bold"))
        navigation_label.pack(pady=20, padx=20)

        ctk.CTkButton(self.navigation_frame, text="Gestion Produits", command=lambda: self.select_frame("produits")).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.navigation_frame, text="Gestion Entrées", command=lambda: self.select_frame("entrees")).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.navigation_frame, text="Gestion Sorties", command=lambda: self.select_frame("sorties")).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.navigation_frame, text="État de Stock", command=lambda: self.select_frame("etat_stock")).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.navigation_frame, text="Mouvements Stock", command=lambda: self.select_frame("mouvements")).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.navigation_frame, text="Graphique Stocks", command=lambda: self.select_frame("graphique")).pack(pady=10, padx=20, fill="x")

        self.produits_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.entrees_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.sorties_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.etat_stock_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.mouvements_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.graphique_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")

        self.creer_widgets_produits()
        self.creer_widgets_entrees()
        self.creer_widgets_sorties()
        self.creer_widgets_etat_stock()
        self.creer_widgets_mouvements()
        self.creer_widgets_graphique()

        self.select_frame("produits")

    def select_frame(self, name):
        for frame in [self.produits_frame, self.entrees_frame, self.sorties_frame, self.etat_stock_frame, self.mouvements_frame, self.graphique_frame]:
            frame.grid_forget()
        
        if name == "produits":
            self.produits_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.rafraichir_liste_produits()
        elif name == "entrees":
            self.entrees_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.rafraichir_liste_entrees()
        elif name == "sorties":
            self.sorties_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.rafraichir_liste_sorties()
        elif name == "etat_stock":
            self.etat_stock_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.rafraichir_etat_stock()
        elif name == "mouvements":
            self.mouvements_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.rafraichir_page_mouvements()
        elif name == "graphique":
            self.graphique_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            self.mettre_a_jour_graphique()

    # =====================================================================================
    # SECTION 1 : PAGE "GESTION PRODUITS"
    # =====================================================================================
    
    def creer_widgets_produits(self):
        self.produits_frame.grid_columnconfigure(0, weight=1)
        self.produits_frame.grid_rowconfigure(3, weight=1)

        form_frame = ctk.CTkFrame(self.produits_frame)
        form_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(form_frame, text="Num Produit:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_num_produit = ctk.CTkEntry(form_frame)
        self.entry_num_produit.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Désignation:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.entry_designation = ctk.CTkEntry(form_frame)
        self.entry_designation.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Stock Initial:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.entry_stock = ctk.CTkEntry(form_frame)
        self.entry_stock.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        button_frame = ctk.CTkFrame(self.produits_frame, fg_color="transparent")
        button_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        button_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        ctk.CTkButton(button_frame, text="Ajouter", command=self.ajouter_produit).grid(row=0, column=0, padx=5)
        ctk.CTkButton(button_frame, text="Modifier", command=self.modifier_produit_ui).grid(row=0, column=1, padx=5)
        ctk.CTkButton(button_frame, text="Supprimer", command=self.supprimer_produit_ui).grid(row=0, column=2, padx=5)
        ctk.CTkButton(button_frame, text="Vider les champs", command=self.vider_champs_produit).grid(row=0, column=3, padx=5)
        
        search_frame = ctk.CTkFrame(self.produits_frame)
        search_frame.grid(row=2, column=0, padx=10, pady=(10, 0), sticky="ew")
        self.entry_recherche_produits = ctk.CTkEntry(search_frame, placeholder_text="Rechercher pour filtrer la liste...")
        self.entry_recherche_produits.pack(fill="x", expand=True, padx=5, pady=5)
        self.entry_recherche_produits.bind("<KeyRelease>", self.rafraichir_liste_produits)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="white", rowheight=25, fieldbackground="#343638", bordercolor="#343638", borderwidth=0)
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
        style.map('Treeview', background=[('selected', '#22559b')])
        style.configure("Treeview.Heading", background="#565b5e", foreground="white", relief="flat", font=('Arial', 10, 'bold'))
        style.map("Treeview.Heading", background=[('active', '#3484F0')])

        tree_frame = ctk.CTkFrame(self.produits_frame)
        tree_frame.grid(row=3, column=0, padx=10, pady=10, sticky="nsew")
        
        columns = ('num', 'designation', 'stock')
        self.tree_produits = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.tree_produits.heading('num', text='Num Produit')
        self.tree_produits.heading('designation', text='Désignation')
        self.tree_produits.heading('stock', text='Stock Actuel')
        self.tree_produits.pack(expand=True, fill="both")
        
        self.tree_produits.bind('<<TreeviewSelect>>', self.on_produit_select)

    def on_produit_select(self, event):
        selected_item = self.tree_produits.focus()
        if not selected_item: return
        
        values = self.tree_produits.item(selected_item, 'values')
        self.vider_champs_produit()
        
        self.entry_num_produit.insert(0, values[0])
        self.entry_designation.insert(0, values[1])
        self.entry_stock.insert(0, values[2])
        
        self.entry_num_produit.configure(state="disabled")

    def vider_champs_produit(self):
        self.entry_num_produit.configure(state="normal")
        self.entry_num_produit.delete(0, 'end')
        self.entry_designation.delete(0, 'end')
        self.entry_stock.delete(0, 'end')
        if self.tree_produits.selection():
            self.tree_produits.selection_remove(self.tree_produits.selection())

    def rafraichir_liste_produits(self, event=None):
        for i in self.tree_produits.get_children():
            self.tree_produits.delete(i)
        
        terme = self.entry_recherche_produits.get()

        if terme:
            produits_a_afficher = gs.rechercher_produits(terme)
        else:
            produits_a_afficher = gs.lister_produits()

        for produit in produits_a_afficher:
            self.tree_produits.insert('', 'end', values=(produit['NumProduit'], produit['Designation'], produit['Stock']))

    def ajouter_produit(self):
        num, designation, stock = self.entry_num_produit.get(), self.entry_designation.get(), self.entry_stock.get()
        
        if not all([num, designation, stock]):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires.")
            return
        try:
            int(stock)
        except ValueError:
            messagebox.showerror("Erreur", "Le stock doit être un nombre.")
            return

        success, message = gs.ajouter_produit(num, designation, stock)
        
        if success:
            messagebox.showinfo("Succès", message)
            self.rafraichir_liste_produits()
            self.vider_champs_produit()
        else:
            messagebox.showerror("Erreur", message)

    def modifier_produit_ui(self):
        num, designation, stock = self.entry_num_produit.get(), self.entry_designation.get(), self.entry_stock.get()
        if not num:
            messagebox.showerror("Erreur", "Veuillez sélectionner un produit dans la liste.")
            return
        
        success, message = gs.modifier_produit(num, designation, stock)
        
        if success:
            messagebox.showinfo("Succès", message)
            self.rafraichir_liste_produits()
            self.vider_champs_produit()
        else:
            messagebox.showerror("Erreur", message)
    
    def supprimer_produit_ui(self):
        num = self.entry_num_produit.get()
        if not num:
            messagebox.showerror("Erreur", "Veuillez sélectionner un produit dans la liste.")
            return
            
        if messagebox.askyesno("Confirmation", f"Voulez-vous vraiment supprimer le produit {num} ?"):
            success, message = gs.supprimer_produit(num)
            if success:
                messagebox.showinfo("Succès", message)
                self.rafraichir_liste_produits()
                self.vider_champs_produit()
            else:
                messagebox.showerror("Erreur", message)

    # =====================================================================================
    # SECTION 2 : PAGE "GESTION ENTRÉES"
    # =====================================================================================
    def creer_widgets_entrees(self):
        self.entrees_frame.grid_columnconfigure(0, weight=1); self.entrees_frame.grid_rowconfigure(1, weight=1)
        form_frame = ctk.CTkFrame(self.entrees_frame); form_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(form_frame, text="Num Bon Entrée:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_num_bon_entree = ctk.CTkEntry(form_frame); self.entry_num_bon_entree.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Produit:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.combo_produit_entree = ctk.CTkComboBox(form_frame, values=[]); self.combo_produit_entree.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Quantité Entrée:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.entry_qte_entree = ctk.CTkEntry(form_frame); self.entry_qte_entree.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        action_frame_entree = ctk.CTkFrame(form_frame, fg_color="transparent")
        action_frame_entree.grid(row=3, column=0, columnspan=2, pady=10)
        self.btn_ajouter_entree = ctk.CTkButton(action_frame_entree, text="Ajouter Entrée", command=self.ajouter_entree)
        self.btn_ajouter_entree.pack(side="left", padx=10)
        self.btn_supprimer_entree = ctk.CTkButton(action_frame_entree, text="Supprimer la sélection", command=self.supprimer_entree_ui, fg_color="#D32F2F", hover_color="#B71C1C")
        self.btn_supprimer_entree.pack(side="left", padx=10)
        
        tree_frame = ctk.CTkFrame(self.entrees_frame); tree_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        columns = ('num_bon', 'num_produit', 'qte', 'date'); self.tree_entrees = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.tree_entrees.heading('num_bon', text='N° Bon Entrée'); self.tree_entrees.heading('num_produit', text='N° Produit'); self.tree_entrees.heading('qte', text='Quantité'); self.tree_entrees.heading('date', text='Date Entrée')
        self.tree_entrees.pack(expand=True, fill="both")
        self.tree_entrees.bind('<<TreeviewSelect>>', self.on_entree_select)

    def on_entree_select(self, event):
        selected_item = self.tree_entrees.focus()
        if selected_item:
            values = self.tree_entrees.item(selected_item, 'values')
            self.selected_entree_id = values[0]
        else:
            self.selected_entree_id = None

    def rafraichir_liste_entrees(self):
        self.selected_entree_id = None
        for i in self.tree_entrees.get_children(): self.tree_entrees.delete(i)
        for entree in gs.lister_entrees(): self.tree_entrees.insert('', 'end', values=(entree['NumBonEntree'], entree['NumProduit'], entree['qteEntree'], entree['dateEntree']))
        
        produits_display = [f"{p['NumProduit']} - {p['Designation']}" for p in gs.lister_produits()]
        
        if produits_display:
            self.combo_produit_entree.configure(values=produits_display, state="normal")
            self.combo_produit_entree.set(produits_display[0])
            self.entry_qte_entree.configure(state="normal")
            self.btn_ajouter_entree.configure(state="normal")
            self.btn_supprimer_entree.configure(state="normal")
        else:
            self.combo_produit_entree.configure(values=[], state="disabled")
            self.combo_produit_entree.set("Veuillez d'abord ajouter un produit")
            self.entry_qte_entree.configure(state="disabled")
            self.btn_ajouter_entree.configure(state="disabled")
            self.btn_supprimer_entree.configure(state="disabled")

    def ajouter_entree(self):
        num_bon, produit_selection, qte = self.entry_num_bon_entree.get(), self.combo_produit_entree.get(), self.entry_qte_entree.get()
        if not all([num_bon, produit_selection, qte]): return messagebox.showerror("Erreur", "Tous les champs sont obligatoires.")
        
        try:
            num_produit = produit_selection.split(' - ')[0]
        except IndexError:
            return messagebox.showerror("Erreur", "Format de produit invalide.")
            
        try: int(qte)
        except ValueError: return messagebox.showerror("Erreur", "La quantité doit être un nombre.")
        
        success, message = gs.enregistrer_entree(num_bon, num_produit, qte)
        if success:
            messagebox.showinfo("Succès", message)
            self.rafraichir_liste_entrees()
            self.entry_num_bon_entree.delete(0, 'end'); self.entry_qte_entree.delete(0, 'end')
        else:
            messagebox.showerror("Erreur", message)

    def supprimer_entree_ui(self):
        if not self.selected_entree_id:
            return messagebox.showwarning("Attention", "Veuillez sélectionner une entrée dans la liste pour la supprimer.")
        
        if messagebox.askyesno("Confirmation", f"Voulez-vous vraiment supprimer l'entrée {self.selected_entree_id} ?\nCette action corrigera le stock du produit concerné."):
            success, message = gs.supprimer_entree(self.selected_entree_id)
            if success:
                messagebox.showinfo("Succès", message)
                self.rafraichir_liste_entrees()
            else:
                messagebox.showerror("Erreur", message)

    # =====================================================================================
    # SECTION 3 : PAGE "GESTION SORTIES"
    # =====================================================================================
    def creer_widgets_sorties(self):
        self.sorties_frame.grid_columnconfigure(0, weight=1); self.sorties_frame.grid_rowconfigure(1, weight=1)
        form_frame = ctk.CTkFrame(self.sorties_frame); form_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(form_frame, text="Num Bon Sortie:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_num_bon_sortie = ctk.CTkEntry(form_frame); self.entry_num_bon_sortie.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Produit:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.combo_produit_sortie = ctk.CTkComboBox(form_frame, values=[]); self.combo_produit_sortie.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(form_frame, text="Quantité Sortie:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.entry_qte_sortie = ctk.CTkEntry(form_frame); self.entry_qte_sortie.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        action_frame_sortie = ctk.CTkFrame(form_frame, fg_color="transparent")
        action_frame_sortie.grid(row=3, column=0, columnspan=2, pady=10)
        self.btn_ajouter_sortie = ctk.CTkButton(action_frame_sortie, text="Ajouter Sortie", command=self.ajouter_sortie)
        self.btn_ajouter_sortie.pack(side="left", padx=10)
        self.btn_supprimer_sortie = ctk.CTkButton(action_frame_sortie, text="Supprimer la sélection", command=self.supprimer_sortie_ui, fg_color="#D32F2F", hover_color="#B71C1C")
        self.btn_supprimer_sortie.pack(side="left", padx=10)
        tree_frame = ctk.CTkFrame(self.sorties_frame); tree_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        columns = ('num_bon', 'num_produit', 'qte', 'date'); self.tree_sorties = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.tree_sorties.heading('num_bon', text='N° Bon Sortie'); self.tree_sorties.heading('num_produit', text='N° Produit'); self.tree_sorties.heading('qte', text='Quantité'); self.tree_sorties.heading('date', text='Date Sortie')
        self.tree_sorties.pack(expand=True, fill="both")
        self.tree_sorties.bind('<<TreeviewSelect>>', self.on_sortie_select)
        
    def on_sortie_select(self, event):
        selected_item = self.tree_sorties.focus()
        if selected_item: self.selected_sortie_id = self.tree_sorties.item(selected_item, 'values')[0]
        else: self.selected_sortie_id = None

    def rafraichir_liste_sorties(self):
        self.selected_sortie_id = None
        for i in self.tree_sorties.get_children(): self.tree_sorties.delete(i)
        for sortie in gs.lister_sorties(): self.tree_sorties.insert('', 'end', values=(sortie['NumBonSortie'], sortie['NumProduit'], sortie['qteSortie'], sortie['dateSortie']))
        produits_display = [f"{p['NumProduit']} - {p['Designation']}" for p in gs.lister_produits()]
        if produits_display:
            self.combo_produit_sortie.configure(values=produits_display, state="normal"); self.combo_produit_sortie.set(produits_display[0])
            self.entry_qte_sortie.configure(state="normal"); self.btn_ajouter_sortie.configure(state="normal"); self.btn_supprimer_sortie.configure(state="normal")
        else:
            self.combo_produit_sortie.configure(values=[], state="disabled"); self.combo_produit_sortie.set("Veuillez d'abord ajouter un produit")
            self.entry_qte_sortie.configure(state="disabled"); self.btn_ajouter_sortie.configure(state="disabled"); self.btn_supprimer_sortie.configure(state="disabled")

    def ajouter_sortie(self):
        num_bon, produit_selection, qte = self.entry_num_bon_sortie.get(), self.combo_produit_sortie.get(), self.entry_qte_sortie.get()
        if not all([num_bon, produit_selection, qte]): return messagebox.showerror("Erreur", "Tous les champs sont obligatoires.")
        try: num_produit = produit_selection.split(' - ')[0]
        except IndexError: return messagebox.showerror("Erreur", "Format de produit invalide.")
        try: int(qte)
        except ValueError: return messagebox.showerror("Erreur", "La quantité doit être un nombre.")
        success, message = gs.enregistrer_sortie(num_bon, num_produit, qte)
        if success:
            messagebox.showinfo("Succès", message)
            self.rafraichir_liste_sorties(); self.entry_num_bon_sortie.delete(0, 'end'); self.entry_qte_sortie.delete(0, 'end')
        else: messagebox.showerror("Erreur", message)

    def supprimer_sortie_ui(self):
        if not self.selected_sortie_id: return messagebox.showwarning("Attention", "Veuillez sélectionner une sortie dans la liste pour la supprimer.")
        if messagebox.askyesno("Confirmation", f"Voulez-vous vraiment supprimer la sortie {self.selected_sortie_id} ?\nCette action corrigera le stock du produit concerné."):
            success, message = gs.supprimer_sortie(self.selected_sortie_id)
            if success: messagebox.showinfo("Succès", message); self.rafraichir_liste_sorties()
            else: messagebox.showerror("Erreur", message)

    # =====================================================================================
    # SECTIONS 4, 5 et 6 : PAGES DE CONSULTATION (État, Mouvements, Graphique)
    # =====================================================================================
    def creer_widgets_etat_stock(self):
        self.etat_stock_frame.grid_rowconfigure(1, weight=1)
        self.etat_stock_frame.grid_columnconfigure(0, weight=1)

        top_frame = ctk.CTkFrame(self.etat_stock_frame)
        top_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        top_frame.grid_columnconfigure(0, weight=1)

        self.entry_recherche_stock = ctk.CTkEntry(top_frame, placeholder_text="Rechercher par N° ou Désignation...")
        self.entry_recherche_stock.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry_recherche_stock.bind("<KeyRelease>", self.rafraichir_etat_stock)

        pdf_button = ctk.CTkButton(top_frame, text="Générer Rapport PDF", command=self.generer_pdf)
        pdf_button.grid(row=0, column=1, sticky="e")
        
        tree_container = ctk.CTkFrame(self.etat_stock_frame)
        tree_container.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        columns = ('num', 'designation', 'stock')
        self.tree_etat_stock = ttk.Treeview(tree_container, columns=columns, show='headings')
        self.tree_etat_stock.heading('num', text='Num Produit')
        self.tree_etat_stock.heading('designation', text='Désignation')
        self.tree_etat_stock.heading('stock', text='Stock')
        self.tree_etat_stock.column("num", width=150)
        self.tree_etat_stock.column("designation", width=300)
        self.tree_etat_stock.column("stock", width=100, anchor='center')
        self.tree_etat_stock.pack(expand=True, fill="both")

    def rafraichir_etat_stock(self, event=None):
        for i in self.tree_etat_stock.get_children():
            self.tree_etat_stock.delete(i)
        
        terme = self.entry_recherche_stock.get()
        
        if terme:
            produits_a_afficher = gs.rechercher_produits(terme)
        else:
            produits_a_afficher = gs.lister_produits()
            
        for produit in produits_a_afficher:
            self.tree_etat_stock.insert('', 'end', values=(produit['NumProduit'], produit['Designation'], produit['Stock']))

    def generer_pdf(self):
        success, message = gs.generer_pdf_etat_stock()
        if success: messagebox.showinfo("Succès", message)
        else: messagebox.showerror("Erreur", message)

    def creer_widgets_mouvements(self):
        self.mouvements_frame.grid_columnconfigure(0, weight=1); self.mouvements_frame.grid_rowconfigure(2, weight=1)
        top_frame = ctk.CTkFrame(self.mouvements_frame); top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        ctk.CTkLabel(top_frame, text="Choisir un produit:").pack(side="left", padx=10)
        self.combo_mvt_produit = ctk.CTkComboBox(top_frame, values=[], command=self.afficher_mouvements_produit)
        self.combo_mvt_produit.pack(side="left", padx=10, fill="x", expand=True)
        info_frame = ctk.CTkFrame(self.mouvements_frame); info_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        self.label_mvt_designation = ctk.CTkLabel(info_frame, text="Désignation : -", font=("Arial", 14)); self.label_mvt_designation.pack(side="left", padx=20)
        self.label_mvt_stock = ctk.CTkLabel(info_frame, text="Stock Actuel : -", font=("Arial", 14, "bold")); self.label_mvt_stock.pack(side="left", padx=20)
        tree_mvt_frame = ctk.CTkFrame(self.mouvements_frame); tree_mvt_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        columns_mvt = ('bon', 'entree', 'sortie', 'date'); self.tree_mouvements = ttk.Treeview(tree_mvt_frame, columns=columns_mvt, show='headings')
        self.tree_mouvements.heading('bon', text='N° Bon'); self.tree_mouvements.heading('entree', text='Entrée'); self.tree_mouvements.heading('sortie', text='Sortie'); self.tree_mouvements.heading('date', text='Date')
        self.tree_mouvements.pack(expand=True, fill="both")
        total_frame = ctk.CTkFrame(self.mouvements_frame); total_frame.grid(row=3, column=0, padx=10, pady=10, sticky="e")
        self.label_total_entrees = ctk.CTkLabel(total_frame, text="Total Entrées : 0", font=("Arial", 12, "bold")); self.label_total_entrees.pack(side="left", padx=10)
        self.label_total_sorties = ctk.CTkLabel(total_frame, text="Total Sorties : 0", font=("Arial", 12, "bold")); self.label_total_sorties.pack(side="left", padx=10)

    def rafraichir_page_mouvements(self):
        produits_display = [f"{p['NumProduit']} - {p['Designation']}" for p in gs.lister_produits()]
        self.combo_mvt_produit.configure(values=produits_display)
        if produits_display: self.combo_mvt_produit.set(produits_display[0]); self.afficher_mouvements_produit(produits_display[0])
        else: self.combo_mvt_produit.set(""); self.afficher_mouvements_produit(None)

    def afficher_mouvements_produit(self, produit_selection):
        for i in self.tree_mouvements.get_children(): self.tree_mouvements.delete(i)
        self.label_mvt_designation.configure(text="Désignation : -"); self.label_mvt_stock.configure(text="Stock Actuel : -")
        self.label_total_entrees.configure(text="Total Entrées : 0"); self.label_total_sorties.configure(text="Total Sorties : 0")
        if not produit_selection: return
        num_produit = produit_selection.split(' - ')[0]
        produit = gs.trouver_produit(num_produit)
        if produit: self.label_mvt_designation.configure(text=f"Désignation : {produit['Designation']}"); self.label_mvt_stock.configure(text=f"Stock Actuel : {produit['Stock']}")
        mouvements = gs.obtenir_mouvements_produit(num_produit); total_entrees, total_sorties = 0, 0
        for mvt in mouvements:
            self.tree_mouvements.insert('', 'end', values=(mvt['bon'], mvt['entree'], mvt['sortie'], mvt['date']))
            if mvt['entree']: total_entrees += int(mvt['entree'])
            if mvt['sortie']: total_sorties += int(mvt['sortie'])
        self.label_total_entrees.configure(text=f"Total Entrées : {total_entrees}"); self.label_total_sorties.configure(text=f"Total Sorties : {total_sorties}")

    def creer_widgets_graphique(self):
        self.graphique_frame.grid_rowconfigure(0, weight=1); self.graphique_frame.grid_columnconfigure(0, weight=1)
        self.fig, self.ax = plt.subplots(figsize=(8, 6), dpi=100); self.fig.patch.set_facecolor('#2b2b2b'); self.ax.set_facecolor('#343638')
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graphique_frame)
        self.canvas.get_tk_widget().pack(side=ctk.TOP, fill=ctk.BOTH, expand=True)

    def mettre_a_jour_graphique(self):
        produits = gs.lister_produits()
        self.ax.clear()
        if not produits:
            self.ax.text(0.5, 0.5, "Aucune donnée à afficher", ha='center', va='center', color='white')
            self.canvas.draw(); return
        designations = [p['Designation'] for p in produits]; stocks = [int(p['Stock']) for p in produits]
        bars = self.ax.bar(designations, stocks, color='#3484F0')
        for bar in bars:
            yval = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width()/2.0, yval, int(yval), va='bottom', ha='center', color='white')
        self.ax.set_title('État Actuel des Stocks par Produit', color='white'); self.ax.set_ylabel('Quantité en Stock', color='white')
        self.ax.tick_params(axis='x', colors='white', rotation=45); self.ax.tick_params(axis='y', colors='white')
        self.ax.spines['top'].set_visible(False); self.ax.spines['right'].set_visible(False)
        self.ax.spines['bottom'].set_color('white'); self.ax.spines['left'].set_color('white')
        self.fig.tight_layout(); self.canvas.draw()

if __name__ == "__main__":
    app = App()
    app.mainloop()