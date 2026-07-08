import sqlite3
from datetime import datetime

from paths import DB_PATH, REPORTS_DIR, ensure_runtime_directories

DATE_FORMAT = '%Y-%m-%d %H:%M:%S'


def _dict_factory(cursor, row):
    result = {}
    for idx, col in enumerate(cursor.description):
        result[col[0]] = row[idx]
    return result


def _get_connection():
    ensure_runtime_directories()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = _dict_factory
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def _clean_text(value):
    return str(value).strip()


def _validate_positive_integer(value, field_name):
    cleaned = _clean_text(value)

    if cleaned == '':
        return False, f"Le champ '{field_name}' est obligatoire.", None

    try:
        parsed = int(cleaned)
    except ValueError:
        return False, f"Le champ '{field_name}' doit être un nombre entier.", None

    if parsed <= 0:
        return False, f"Le champ '{field_name}' doit être supérieur à 0.", None

    return True, '', parsed


def _validate_non_negative_integer(value, field_name):
    cleaned = _clean_text(value)

    if cleaned == '':
        return False, f"Le champ '{field_name}' est obligatoire.", None

    try:
        parsed = int(cleaned)
    except ValueError:
        return False, f"Le champ '{field_name}' doit être un nombre entier.", None

    if parsed < 0:
        return False, f"Le champ '{field_name}' ne peut pas être négatif.", None

    return True, '', parsed


def _movement_exists(table_name, product_number):
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) as total FROM {table_name} WHERE num_produit = ?", (product_number,))
    result = cursor.fetchone()
    conn.close()
    return int(result['total']) > 0


# --- Section 1 : Gestion des produits ---

def ajouter_produit(num_produit, designation, stock_initial):
    num_produit = _clean_text(num_produit)
    designation = _clean_text(designation)

    if not num_produit:
        return False, "Le numéro produit est obligatoire."

    if not designation:
        return False, "La désignation est obligatoire."

    is_valid, message, parsed_stock = _validate_non_negative_integer(stock_initial, 'Stock initial')
    if not is_valid:
        return False, message

    if trouver_produit(num_produit):
        return False, f"Impossible d'ajouter : le produit '{num_produit}' existe déjà."

    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO produits (num_produit, designation, stock) VALUES (?, ?, ?)",
            (num_produit, designation, parsed_stock)
        )
        conn.commit()
        return True, "Produit ajouté avec succès."
    except sqlite3.IntegrityError:
        return False, "Impossible d'ajouter ce produit à cause d'une contrainte de base de données."
    except sqlite3.Error as error:
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def lister_produits():
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT num_produit as NumProduit, designation as Designation, stock as Stock FROM produits ORDER BY num_produit"
    )
    produits = cursor.fetchall()
    conn.close()
    return produits


def trouver_produit(num_produit):
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT num_produit as NumProduit, designation as Designation, stock as Stock FROM produits WHERE num_produit = ?",
        (_clean_text(num_produit),)
    )
    produit = cursor.fetchone()
    conn.close()
    return produit


def supprimer_produit(num_produit):
    num_produit = _clean_text(num_produit)

    if _movement_exists('entrees', num_produit) or _movement_exists('sorties', num_produit):
        return False, "Impossible de supprimer ce produit car des mouvements de stock lui sont associés."

    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM produits WHERE num_produit = ?", (num_produit,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Produit non trouvé."
        return True, "Produit supprimé avec succès."
    except sqlite3.Error as error:
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def modifier_produit(num_produit, nouvelle_designation, nouveau_stock):
    num_produit = _clean_text(num_produit)
    nouvelle_designation = _clean_text(nouvelle_designation)

    if not num_produit:
        return False, "Le numéro produit est obligatoire."

    if not nouvelle_designation:
        return False, "La désignation est obligatoire."

    is_valid, message, parsed_stock = _validate_non_negative_integer(nouveau_stock, 'Stock')
    if not is_valid:
        return False, message

    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produits SET designation = ?, stock = ? WHERE num_produit = ?",
            (nouvelle_designation, parsed_stock, num_produit)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Produit non trouvé."
        return True, "Produit modifié avec succès."
    except sqlite3.IntegrityError:
        return False, "Modification impossible à cause d'une contrainte de base de données."
    except sqlite3.Error as error:
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def rechercher_produits(terme_recherche):
    conn = _get_connection()
    cursor = conn.cursor()
    terme_like = f"%{_clean_text(terme_recherche)}%"
    query = """
        SELECT num_produit as NumProduit, designation as Designation, stock as Stock
        FROM produits
        WHERE LOWER(num_produit) LIKE LOWER(?) OR LOWER(designation) LIKE LOWER(?)
        ORDER BY num_produit
    """
    cursor.execute(query, (terme_like, terme_like))
    produits = cursor.fetchall()
    conn.close()
    return produits


# --- Section 2 : Gestion des mouvements ---

def enregistrer_entree(num_bon, num_produit, quantite):
    num_bon = _clean_text(num_bon)
    num_produit = _clean_text(num_produit)

    if not num_bon:
        return False, "Le numéro de bon d'entrée est obligatoire."

    if not trouver_produit(num_produit):
        return False, f"Erreur : le produit '{num_produit}' est inconnu."

    is_valid, message, parsed_quantity = _validate_positive_integer(quantite, 'Quantité entrée')
    if not is_valid:
        return False, message

    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        current_date = datetime.now().strftime(DATE_FORMAT)

        cursor.execute(
            "INSERT INTO entrees (num_bon_entree, num_produit, qte_entree, date_entree) VALUES (?, ?, ?, ?)",
            (num_bon, num_produit, parsed_quantity, current_date)
        )
        cursor.execute(
            "UPDATE produits SET stock = stock + ? WHERE num_produit = ?",
            (parsed_quantity, num_produit)
        )

        conn.commit()
        return True, "Entrée enregistrée et stock mis à jour."
    except sqlite3.IntegrityError:
        if conn:
            conn.rollback()
        return False, "Ce numéro de bon d'entrée existe déjà ou les données sont invalides."
    except sqlite3.Error as error:
        if conn:
            conn.rollback()
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def enregistrer_sortie(num_bon, num_produit, quantite):
    num_bon = _clean_text(num_bon)
    num_produit = _clean_text(num_produit)

    if not num_bon:
        return False, "Le numéro de bon de sortie est obligatoire."

    produit = trouver_produit(num_produit)
    if not produit:
        return False, f"Erreur : le produit '{num_produit}' est inconnu."

    is_valid, message, parsed_quantity = _validate_positive_integer(quantite, 'Quantité sortie')
    if not is_valid:
        return False, message

    if int(produit['Stock']) < parsed_quantity:
        return False, f"Stock insuffisant. Il ne reste que {produit['Stock']} unité(s)."

    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        current_date = datetime.now().strftime(DATE_FORMAT)
        cursor.execute(
            "INSERT INTO sorties (num_bon_sortie, num_produit, qte_sortie, date_sortie) VALUES (?, ?, ?, ?)",
            (num_bon, num_produit, parsed_quantity, current_date)
        )
        cursor.execute(
            "UPDATE produits SET stock = stock - ? WHERE num_produit = ?",
            (parsed_quantity, num_produit)
        )
        conn.commit()
        return True, "Sortie enregistrée et stock mis à jour."
    except sqlite3.IntegrityError:
        if conn:
            conn.rollback()
        return False, "Ce numéro de bon de sortie existe déjà ou les données sont invalides."
    except sqlite3.Error as error:
        if conn:
            conn.rollback()
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def lister_entrees():
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT num_bon_entree as NumBonEntree, num_produit as NumProduit, qte_entree as qteEntree, date_entree as dateEntree FROM entrees ORDER BY date_entree DESC"
    )
    entrees = cursor.fetchall()
    conn.close()
    return entrees


def lister_sorties():
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT num_bon_sortie as NumBonSortie, num_produit as NumProduit, qte_sortie as qteSortie, date_sortie as dateSortie FROM sorties ORDER BY date_sortie DESC"
    )
    sorties = cursor.fetchall()
    conn.close()
    return sorties


def supprimer_entree(num_bon_entree):
    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT num_produit, qte_entree FROM entrees WHERE num_bon_entree = ?",
            (_clean_text(num_bon_entree),)
        )
        entree = cursor.fetchone()

        if not entree:
            return False, "L'entrée à supprimer n'a pas été trouvée."

        produit = trouver_produit(entree['num_produit'])
        if not produit:
            return False, "Le produit associé à cette entrée n'existe plus."

        if int(produit['Stock']) < int(entree['qte_entree']):
            return False, "Suppression impossible car le stock actuel est inférieur à la quantité de cette entrée."

        cursor.execute("DELETE FROM entrees WHERE num_bon_entree = ?", (_clean_text(num_bon_entree),))
        cursor.execute(
            "UPDATE produits SET stock = stock - ? WHERE num_produit = ?",
            (entree['qte_entree'], entree['num_produit'])
        )

        conn.commit()
        return True, "Entrée supprimée et stock corrigé."
    except sqlite3.Error as error:
        if conn:
            conn.rollback()
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def supprimer_sortie(num_bon_sortie):
    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT num_produit, qte_sortie FROM sorties WHERE num_bon_sortie = ?",
            (_clean_text(num_bon_sortie),)
        )
        sortie = cursor.fetchone()

        if not sortie:
            return False, "La sortie à supprimer n'a pas été trouvée."

        cursor.execute("DELETE FROM sorties WHERE num_bon_sortie = ?", (_clean_text(num_bon_sortie),))
        cursor.execute(
            "UPDATE produits SET stock = stock + ? WHERE num_produit = ?",
            (sortie['qte_sortie'], sortie['num_produit'])
        )

        conn.commit()
        return True, "Sortie supprimée et stock corrigé."
    except sqlite3.Error as error:
        if conn:
            conn.rollback()
        return False, f"Une erreur est survenue : {error}"
    finally:
        if conn:
            conn.close()


def obtenir_mouvements_produit(num_produit):
    conn = _get_connection()
    cursor = conn.cursor()
    query = """
        SELECT num_bon_entree AS bon, qte_entree AS entree, '' AS sortie, date_entree AS date
        FROM entrees
        WHERE num_produit = ?
        UNION ALL
        SELECT num_bon_sortie AS bon, '' AS entree, qte_sortie AS sortie, date_sortie AS date
        FROM sorties
        WHERE num_produit = ?
        ORDER BY date
    """
    cursor.execute(query, (_clean_text(num_produit), _clean_text(num_produit)))
    mouvements = cursor.fetchall()
    conn.close()
    return mouvements


# --- Section 3 : Fonctions bonus ---

def generer_pdf_etat_stock():
    try:
        from fpdf import FPDF

        ensure_runtime_directories()
        produits = lister_produits()
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, "Recapitulatif de l'etat des stocks", 0, 1, 'C')
        pdf.ln(10)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(40, 10, 'Num Produit', 1, 0, 'C')
        pdf.cell(110, 10, 'Designation', 1, 0, 'C')
        pdf.cell(40, 10, 'Stock', 1, 1, 'C')
        pdf.set_font('Arial', '', 12)

        if not produits:
            pdf.cell(0, 10, 'Aucun produit dans le stock.', 1, 1, 'C')
        else:
            for produit in produits:
                pdf.cell(40, 10, str(produit['NumProduit']), 1, 0)
                pdf.cell(110, 10, str(produit['Designation'])[:50], 1, 0)
                pdf.cell(40, 10, str(produit['Stock']), 1, 1, 'R')

        report_name = f"etat_stock_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.pdf"
        report_path = REPORTS_DIR / report_name
        pdf.output(str(report_path))
        return True, f"PDF généré avec succès : {report_path}"
    except Exception as error:
        return False, f"Erreur lors de la génération du PDF : {error}"
