from datetime import datetime
from config import MONTANT_MIN, SOLDE_MAX, PLAFOND_JOUR, TAUX_TRANSFERT, GRILLE_RETRAIT


def formater_montant(montant):
    return f"{montant:,} FCFA".replace(",", " ")


def calculer_frais_retrait(montant):
    for plafond, frais in GRILLE_RETRAIT:
        if montant <= plafond:
            return frais
    return None


def calculer_frais_transfert(montant):
    return montant * TAUX_TRANSFERT // 100


def ajouter_historique(compte, type_op, montant, frais, contrepartie=None):
    transaction = {
        "date": datetime.now().isoformat(timespec="seconds"),
        "type": type_op,
        "montant": montant,
        "frais": frais
    }
    if contrepartie:
        transaction["contrepartie"] = contrepartie
    compte["historique"].append(transaction)


def sorties_du_jour(compte):
    """Calcule le total des retraits et transferts (hors frais) effectués aujourd'hui."""
    aujourd_hui = datetime.now().date()
    total_jour = 0
    for t in compte.get("historique", []):
        if t.get("type") in ("retrait", "transfert") and t.get("date"):
            try:
                date_tx = datetime.fromisoformat(t["date"]).date()
                if date_tx == aujourd_hui:
                    total_jour += t["montant"]
            except (ValueError, TypeError):
                continue
    return total_jour


def deposer(compte, montant):
    try:
        if not isinstance(montant, int) or isinstance(montant, bool):
            raise ValueError("Le montant doit être un nombre entier.")
        if montant < MONTANT_MIN:
            raise ValueError(f"Le montant minimum est de {formater_montant(MONTANT_MIN)}.")
        if compte["solde"] + montant > SOLDE_MAX:
            raise ValueError(f"Dépôt refusé : le solde ne peut dépasser {formater_montant(SOLDE_MAX)}.")

        compte["solde"] += montant
        ajouter_historique(compte, "depot", montant, 0)
        return f" Dépôt de {formater_montant(montant)} réussi."
    except ValueError:
        raise


def retirer(compte, montant):
    try:
        if not isinstance(montant, int) or isinstance(montant, bool):
            raise ValueError("Le montant doit être un nombre entier.")
        if montant < MONTANT_MIN:
            raise ValueError(f"Le montant minimum est de {formater_montant(MONTANT_MIN)}.")

        frais = calculer_frais_retrait(montant)
        if frais is None:
            raise ValueError("Montant trop élevé pour un retrait.")

        total = montant + frais
        if total > compte["solde"]:
            raise ValueError("Solde insuffisant pour couvrir le montant et les frais.")
        if sorties_du_jour(compte) + montant > PLAFOND_JOUR:
            raise ValueError(f"Plafond journalier atteint (max {formater_montant(PLAFOND_JOUR)}).")

        compte["solde"] -= total
        ajouter_historique(compte, "retrait", montant, frais)
        return f" Retrait de {formater_montant(montant)} (frais : {formater_montant(frais)})."
    except ValueError:
        raise


def envoyer(comptes_dict, num_source, num_dest, montant):
    try:
        if num_source == num_dest:
            raise ValueError("Impossible d'envoyer de l'argent à soi-même.")
        if num_dest not in comptes_dict:
            raise ValueError("Compte destinataire introuvable.")
        if not isinstance(montant, int) or isinstance(montant, bool):
            raise ValueError("Le montant doit être un nombre entier.")
        if montant < MONTANT_MIN:
            raise ValueError(f"Le montant minimum est de {formater_montant(MONTANT_MIN)}.")

        compte_src = comptes_dict[num_source]
        compte_dest = comptes_dict[num_dest]
        frais = calculer_frais_transfert(montant)
        total = montant + frais

        if total > compte_src["solde"]:
            raise ValueError("Solde insuffisant.")
        if compte_dest["solde"] + montant > SOLDE_MAX:
            raise ValueError("Le solde du destinataire dépasserait le plafond autorisé.")
        if sorties_du_jour(compte_src) + montant > PLAFOND_JOUR:
            raise ValueError("Plafond journalier de sorties atteint.")

        compte_src["solde"] -= total
        compte_dest["solde"] += montant

        ajouter_historique(compte_src, "transfert", montant, frais, contrepartie=compte_dest["titulaire"])
        ajouter_historique(compte_dest, "depot", montant, 0, contrepartie=compte_src["titulaire"])
        return f"Transfert de {formater_montant(montant)} vers {compte_dest['titulaire']} effectué."
    except ValueError:
        raise


def afficher_historique(compte):
    print("\n--- Historique ---")
    if not compte["historique"]:
        print("Aucune transaction enregistrée.")
        return
    total_frais = 0
    for i, t in enumerate(compte["historique"], start=1):
        type_op = t["type"].capitalize()
        montant_fmt = formater_montant(t["montant"])
        frais_fmt = formater_montant(t["frais"])
        details = f"frais : {frais_fmt}"
        if "contrepartie" in t:
            details += f" (avec {t['contrepartie']})"
        print(f"{i}. {type_op:<10} {montant_fmt}   {details}")
        total_frais += t["frais"]
    print(f"Total des frais payés : {formater_montant(total_frais)}")


def connexion(comptes_dict):
    tentatives_inconnues = 0
    MAX_TENTATIVES = 3
    comptes_bloques = set()

    while True:
        numero = input("Numéro de compte : ")
        if numero in comptes_bloques:
            print(" Ce compte est bloqué suite à trop de tentatives infructueuses.")
            continue
        if numero in comptes_dict:
            print(f"Bienvenue {comptes_dict[numero]['titulaire']} !\n")
            return numero
        else:
            tentatives_inconnues += 1
            restants = MAX_TENTATIVES - tentatives_inconnues
            print(f" Compte introuvable. Il vous reste {restants} tentative(s).")
            if tentatives_inconnues >= MAX_TENTATIVES:
                print(" Accès bloqué définitivement pour ce poste après 3 faux numéros.")
                comptes_bloques.add(numero)
                exit()