import os
import pandas as pd
from analyse import charger_transaction, statistique_globale
from fraude import comptes_a_surveiller

def generer_rapport_operateur():
    print(" === GÉNÉRATION DU RAPPORT OPÉRATEUR  ===")
    
    df = charger_transaction("comptes.json")
    if df.empty:
        print("Aucune transaction trouvée pour générer le rapport.")
        return


    dossier_sortie = "rapport"
    if not os.path.exists(dossier_sortie):
        os.makedirs(dossier_sortie)

    stats = statistique_globale(df)
    surveillance = comptes_a_surveiller(df)

    print("\n1. ACTIVITÉ")
    print(f"  • Période couverte : Du {df['date'].min()} au {df['date'].max()}")
    print(f"  • Nombre de transactions : {stats.get('nb_operations', 0)}")
    print(f"  • Volume total : {stats.get('volume_total', 0):,.2f} FCFA".replace(",", " "))
    print(f"  • Montant médian : {stats.get('montant_median', 0):,.2f} FCFA".replace(",", " "))

    
    print("\n2. REVENUS")
    print(f"  • Frais perçus au total : {stats.get('frais_totaux', 0):,.2f} FCFA".replace(",", " "))


    print("\n3. USAGE")
    print(f"  • Heure de pointe : {stats.get('heure_de_pointe', 'N/A')}")
    if not df.empty:
        jour_actif = df["date"].dt.day_name().mode()[0] if not df["date"].dt.day_name().mode().empty else "N/A"
        print(f"  • Jour de la semaine le plus actif : {jour_actif}")


    print("\n4. TOP COMPTES (Masqués pour confidentialité)")
    if not df.empty:
        top_comptes = df.groupby("compte")["montant"].sum().nlargest(5)
        for c, vol in top_comptes.items():
            c_masque = f"{c[:2]}******{c[-2:]}"
            print(f"  • Compte {c_masque} — Volume : {vol:,.2f} FCFA".replace(",", " "))

    
    print("\n5. ALERTES DE FRAUDE")
    if not surveillance.empty:
        print(f"  • Nombre de comptes à surveiller : {len(surveillance)}")
        # Sauvegarde du CSV des alertes dans le dossier rapport/
        chemin_csv_alertes = os.path.join(dossier_sortie, "alertes.csv")
        surveillance.to_csv(chemin_csv_alertes, index=False, encoding="utf-8")
        print(f"  • Fichier d'alerte exporté : {chemin_csv_alertes}")
        
        for idx, row in surveillance.iterrows():
            c_masque = f"{row['compte'][:2]}******{row['compte'][-2:]}"
            print(f"    -> Compte {c_masque} ({row['titulaire']}) : {row['alertes']} alerte(s) [Nuit: {row['nuit']}, Rafale: {row['rafale']}, Inhabituel: {row['inhabituel']}]")
    else:
        print("  • Aucune alerte critique détectée.")

    try:
    
        ax1 = df["type"].value_counts().plot(kind="bar", title="Transactions par type")
        fig1 = ax1.get_figure()
        fig1.savefig(os.path.join(dossier_sortie, "repartition_types.png"), bbox_inches="tight")
        fig1.clear()

    
        df["heure"] = df["date"].dt.hour
        ax2 = df["heure"].value_counts().sort_index().plot(kind="line", title="Activite par heure")
        fig2 = ax2.get_figure()
        fig2.savefig(os.path.join(dossier_sortie, "activite_horaire.png"), bbox_inches="tight")
        fig2.clear()

        
        if not surveillance.empty:
            ax3 = surveillance.set_index("titulaire")["alertes"].plot(kind="bar", color="crimson", title="Alertes par compte")
            fig3 = ax3.get_figure()
            fig3.savefig(os.path.join(dossier_sortie, "graphique_alertes.png"), bbox_inches="tight")
            fig3.clear()
            
        print(f"\n Les graphiques et le dossier '{dossier_sortie}' sont complets.")
    except Exception as e:
        print(f" Erreur lors de la génération des graphiques : {e}")

if __name__ == "__main__":
    generer_rapport_operateur()