import pandas as pd


SEUIL_NUIT_DEBUT = 22  # 22h
SEUIL_NUIT_FIN = 6     # 6h
SEUIL_RAFALE_NB = 3    
SEUIL_MONTANT_INHABITUEL = 200000 

def regle_nuit(df):
    """Ajoute la colonne alerte_nuit (1 si l'opération a lieu entre 22h et 6h, sinon 0)."""
    if df.empty:
        df["alerte_nuit"] = 0
        return df
    
    heures = df["date"].dt.hour
    df["alerte_nuit"] = ((heures >= SEUIL_NUIT_DEBUT) | (heures < SEUIL_NUIT_FIN)).astype(int)
    return df

def regle_rafale(df):
    """Ajoute la colonne alerte_rafale (détecte les opérations rapprochées)."""
    if df.empty:
        df["alerte_rafale"] = 0
        return df
    

    df = df.sort_values(by=["compte", "date"])
    
    df["diff_minutes"] = df.groupby("compte")["date"].diff().dt.total_seconds() / 60
    

    df["alerte_rafale"] = ((df["diff_minutes"] >= 0) & (df["diff_minutes"] < 5)).astype(int)
    df = df.drop(columns=["diff_minutes"])
    return df

def regle_inhabituel(df):
    """Ajoute la colonne alerte_inhabituel (montants supérieurs au seuil)."""
    if df.empty:
        df["alerte_inhabituel"] = 0
        return df
    
    df["alerte_inhabituel"] = (df["montant"] > SEUIL_MONTANT_INHABITUEL).astype(int)
    return df

def comptes_a_surveiller(df):
    
    if df.empty:
        return pd.DataFrame()
    
    # Application successive des règles
    df = regle_nuit(df)
    df = regle_rafale(df)
    df = regle_inhabituel(df)
    
    # Somme des alertes par compte et par titulaire
    df["nb_alertes"] = df["alerte_nuit"] + df["alerte_rafale"] + df["alerte_inhabituel"]
    
    surveillance = (
        df.groupby(["compte", "titulaire"])
        .agg(
            operations=("montant", "count"),
            alertes=("nb_alertes", "sum"),
            nuit=("alerte_nuit", "sum"),
            rafale=("alerte_rafale", "sum"),
            inhabituel=("alerte_inhabituel", "sum")
        )
        .reset_index()
    )
    
    surveillance = surveillance[surveillance["alertes"] > 0].sort_values(by="alertes", ascending=False)
    return surveillance