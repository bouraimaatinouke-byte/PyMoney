from donnees import comptes as comptes_defaut
from stockage import charger_donnees, sauvegarder_donnees, exporter_csv_compte
from operation import (
    formater_montant, 
    deposer, 
    retirer, 
    envoyer, 
    afficher_historique, 
    connexion
)
from analyse import charger_transaction, statistique_globale, statistique_compte, graphique

print("=== PyMoney v2.0 ===")

comptes = charger_donnees(comptes_defaut)


num_compte_actuel = connexion(comptes)
compte_actuel = comptes[num_compte_actuel]


while True:
    print("\n=== COMPTE ===")
    print(f"Compte    : {num_compte_actuel[:2]}******{num_compte_actuel[-2:]}")
    print(f"Titulaire : {compte_actuel['titulaire']}")
    print(f"Solde     : {formater_montant(compte_actuel['solde'])}")

    print("\n--- MENU PRINCIPAL ---")
    print("1. Solde")
    print("2. Dépôt")
    print("3. Retrait")
    print("4. Transfert")
    print("5. Historique")
    print("6. Exporter en CSV")
    print("7. Rapport d'analyse global")
    print("8. Mes statistiques (Export CSV + Stats du compte)")
    print("0. Quitter")
    
    choix = input("Votre choix : ")

    if choix == "1":
        print(f"Solde actuel : {formater_montant(compte_actuel['solde'])}")

    elif choix == "2":
        try:
            montant = int(input("Montant du dépôt : "))
            succes, message = deposer(compte_actuel, montant)
            print(message)
            if succes:
                sauvegarder_donnees(comptes)
        except ValueError:
            print(" Veuillez saisir un nombre entier valide.")

    elif choix == "3":
        try:
            montant = int(input("Montant du retrait : "))
            succes, message = retirer(compte_actuel, montant)
            print(message)
            if succes:
                sauvegarder_donnees(comptes)
        except ValueError:
            print(" Veuillez saisir un nombre entier valide.")

    elif choix == "4":
        num_dest = input("Numéro du destinataire : ")
        try:
            montant = int(input("Montant à transférer : "))
            succes, message = envoyer(comptes, num_compte_actuel, num_dest, montant)
            print(message)
            if succes:
                sauvegarder_donnees(comptes)
        except ValueError:
            print(" Veuillez saisir un nombre entier valide.")

    elif choix == "5":
        afficher_historique(compte_actuel)

    elif choix == "6":
        chemin = input("Entrez le chemin ou le nom du fichier CSV (ex: historique.csv) : ")
        succes, message = exporter_csv_compte(compte_actuel, chemin)
        print(message)

    elif choix == "7":
        print("\n === RAPPORT D'ANALYSE  ===")
        df = charger_transaction("comptes.json")
        if not df.empty:
            stats_glob = statistique_globale(df)
            for k, v in stats_glob.items():
                print(f"  • {k} : {v}")
            graphique(df)
            print(" Graphiques PNG mis à jour.")
        else:
            print(" Aucune donnée disponible.")

    elif choix == "8":
        print(f"\n === MES STATISTIQUES ({compte_actuel['titulaire'].upper()}) ===")
        nom_defaut_csv = f"historique_{num_compte_actuel}.csv"
        chemin_csv = input(f"Chemin du fichier CSV d'export [Défaut: {nom_defaut_csv}] : ").strip()
        if not chemin_csv:
            chemin_csv = nom_defaut_csv
            
        succes_exp, msg_exp = exporter_csv_compte(compte_actuel, chemin_csv)
        print(msg_exp)
        
        df = charger_transaction("comptes.json")
        if not df.empty:
            stats_cpt = statistique_compte(df, num_compte_actuel)
            print(f"\n--- Indicateurs statistiques de votre compte ---")
            for k, v in stats_cpt.items():
                print(f"  • {k} : {v}")
        else:
            print(" Impossible de calculer les statistiques.")

    elif choix == "0":
        sauvegarder_donnees(comptes)
        print(f"À bientôt {compte_actuel['titulaire']} !")
        break

    else:
        print(" Choix invalide, veuillez réessayer.")