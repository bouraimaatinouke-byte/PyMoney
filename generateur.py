import random
from datetime import datetime, timedelta
from operation import calculer_frais_retrait, calculer_frais_transfert

TYPES = ["depot", "retrait", "transfert"]
POIDS = [50, 35, 15]

def date_aleatoire(jours=30):
    maintenant = datetime.now()
    delta = timedelta(days=random.randint(0, jours), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    return (maintenant - delta).isoformat(timespec="seconds")

def generer_transactions(comptes, n=20, jours=30, graine=None):
    if graine is not None:
        random.seed(graine)
    
    numeros = list(comptes.keys())
    for _ in range(n):
        num = random.choice(numeros)
        type_op = random.choices(TYPES, weights=POIDS)[0]
        montant = random.randint(1, 1000) * 100
        
        frais = 0
        contrepartie = None
        if type_op == "retrait":
            frais = calculer_frais_retrait(montant) or 1000
        elif type_op == "transfert":
            frais = calculer_frais_transfert(montant)
            destinataires = [n for n in numeros if n != num]
            if destinataires:
                contrepartie = random.choice(destinataires)
        
        transaction = {
            "date": date_aleatoire(jours),
            "type": type_op,
            "montant": montant,
            "frais": frais
        }
        if contrepartie:
            transaction["contrepartie"] = contrepartie
            
        comptes[num]["historique"].append(transaction)

if __name__ == "__main__":
    from donnees import comptes
    generer_transactions(comptes, 20, graine=42)
    print("20 transactions fictives générées avec succès.")