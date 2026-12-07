import json
import os
import csv

FICHIER_DONNEES = "comptes.json"

def charger_donnees(comptes_par_defaut):
    """Charge les comptes depuis un fichier JSON, ou initialise avec les valeurs par défaut."""
    if os.path.exists(FICHIER_DONNEES):
        try:
            with open(FICHIER_DONNEES, "r", encoding="utf-8") as f:
                print(" Données chargées depuis le fichier de stockage.")
                return json.load(f)
        except Exception as e:
            print(f"Erreur lors du chargement : {e}. Utilisation des données par défaut.")
    return comptes_par_defaut

def sauvegarder_donnees(comptes):
    """Sauvegarde l'état actuel des comptes dans un fichier JSON."""
    try:
        with open(FICHIER_DONNEES, "w", encoding="utf-8") as f:
            json.dump(comptes, f, ensure_ascii=False, indent=4)
        print(" Données sauvegardées avec succès.")
    except Exception as e:
        print(f" Erreur lors de la sauvegarde : {e}")

def exporter_csv_compte(compte, chemin_fichier):
    """Exporte l'historique des transactions d'un compte vers un fichier CSV au chemin spécifié."""
    try:
        
        dossier = os.path.dirname(chemin_fichier)
        if dossier and not os.path.exists(dossier):
            os.makedirs(dossier)

        with open(chemin_fichier, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            writer.writerow(["Date", "Type", "Montant (FCFA)", "Frais (FCFA)", "Contrepartie"])
            
        
            for t in compte.get("historique", []):
                writer.writerow([
                    t.get("date", ""),
                    t.get("type", ""),
                    t.get("montant", 0),
                    t.get("frais", 0),
                    t.get("contrepartie", "-")
                ])
        return True, f" Export CSV réussi dans : {chemin_fichier}"
    except Exception as e:
        return False, f" Erreur lors de l'export CSV : {e}"