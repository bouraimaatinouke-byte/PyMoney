import os
import pandas as pd
def charger_transaction(chemin_fichier="transaction.csv"):
    """
    Charge les transactions (CSV ou JSON) en s'adaptant automatiquement
    aux noms de colonnes et en nettoyant les données.
    """
    if not os.path.exists(chemin_fichier):
        print(f" Le fichier {chemin_fichier} est introuvable.")
        return pd.DataFrame()
    
    try:
        if chemin_fichier.endswith('.csv'):
            df = pd.read_csv(chemin_fichier)
        else:
            import json
            with open(chemin_fichier, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            lignes = []
            for num_compte, infos in data.items():
                titulaire = infos.get("titulaire", "Inconnu")
                for t in infos.get("historique", []):
                    lignes.append({
                        "compte": num_compte,
                        "titulaire": titulaire,
                        "date": t.get("date"),
                        "type": t.get("type"),
                        "montant": t.get("montant", 0),
                        "frais": t.get("frais", 0),
                        "contrepartie": t.get("contrepartie", "-")
                    })
            df = pd.DataFrame(lignes)
            
    except Exception as e:
        print(f" Erreur lors de la lecture du fichier : {e}")
        return pd.DataFrame()
        
    if df.empty:
        return df

    # Normalisation des noms de colonnes (passe tout en minuscules pour éviter les erreurs de casse)
    df.columns = [str(col).strip().lower() for col in df.columns]

    
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if "montant" in df.columns:
        df["montant"] = pd.to_numeric(df["montant"], errors="coerce").fillna(0)
    if "frais" in df.columns:
        df["frais"] = pd.to_numeric(df["frais"], errors="coerce").fillna(0)
    

    cols_to_check = [col for col in ["date", "type"] if col in df.columns]
    if cols_to_check:
        df = df.dropna(subset=cols_to_check)
        
    print("Chargement et nettoyage des données terminés avec succès.")
    return df

def statistique_globale(df):
    if df.empty:
        return {}
        
    nb_operations = len(df)
    volume_total = df["montant"].sum()
    frais_totaux = df["frais"].sum()
    montant_median = df["montant"].median()
    
    df["heure"] = df["date"].dt.hour
    heure_pointe = df["heure"].mode()[0] if not df["heure"].mode().empty else 0
    
    return {
        "nb_operations": int(nb_operations),
        "volume_total": float(volume_total),
        "frais_totaux": float(frais_totaux),
        "montant_median": float(montant_median),
        "heure_de_pointe": f"{heure_pointe}h - {heure_pointe + 1}h"
    }

def statistique_compte(df, numero_compte):
    """
    3. Calcule les indicateurs pour un compte spécifique 
    avec la répartition détaillée par type d'opération.
    """
    if df.empty:
        return {"message": "Aucune donnée disponible."}
        
    df_compte = df[df["compte"] == numero_compte]
    if df_compte.empty:
        return {"message": f"Aucune transaction trouvée pour le compte {numero_compte}."}
        
    stats_base = statistique_globale(df_compte)
    repartition_type = df_compte["type"].value_counts().to_dict()
    
    return {
        **stats_base,
        "repartition_par_type": repartition_type
    }

def graphique(df, dossier_sortie="./"):

    if df.empty:
        print("DataFrame vide, impossible de générer les graphiques.")
        return []
        
    if not os.path.exists(dossier_sortie):
        os.makedirs(dossier_sortie)
        
    fichiers_crees = []
    
    try:
        
        ax1 = df["type"].value_counts().plot(kind="bar", title="Transactions par type")
        fig1 = ax1.get_figure()
        chemin_1 = os.path.join(dossier_sortie, "repartition_types.png")
        fig1.savefig(chemin_1, bbox_inches="tight")
        fig1.clear()
        fichiers_crees.append(chemin_1)
        
        
        df["heure"] = df["date"].dt.hour
        ax2 = df["heure"].value_counts().sort_index().plot(kind="line", title="Activite par heure")
        fig2 = ax2.get_figure()
        chemin_2 = os.path.join(dossier_sortie, "activite_horaire.png")
        fig2.savefig(chemin_2, bbox_inches="tight")
        fig2.clear()
        fichiers_crees.append(chemin_2)
        
        
        df_temp = df.set_index("date").resample("D")["montant"].sum()
        ax3 = df_temp.plot(kind="area", title="Volume journalier")
        fig3 = ax3.get_figure()
        chemin_3 = os.path.join(dossier_sortie, "volume_temps.png")
        fig3.savefig(chemin_3, bbox_inches="tight")
        fig3.clear()
        fichiers_crees.append(chemin_3)
        
        print(f" 3 graphiques PNG générés avec succès dans : {dossier_sortie}")
    except Exception as e:
        print(f" Erreur lors de la génération des graphiques : {e}")
        
    return fichiers_crees

if __name__ == "__main__":
    
    print("=== DÉBUT DU TEST DU MODULE ANALYSE ===")
    df_transactions = charger_transaction("comptes.json")
    
    if not df_transactions.empty:
        print("\n--- STATISTIQUES GLOBALES ---")
        print(statistique_globale(df_transactions))
        
        premier_compte = df_transactions["compte"].iloc[0]
        print(f"\n--- STATISTIQUES POUR LE COMPTE {premier_compte} ---")
        print(statistique_compte(df_transactions, premier_compte))
        
        print("\n--- GÉNÉRATION DES GRAPHIQUES ---")
        graphique(df_transactions)
    else:
        print(" Aucune donnée à analyser.")