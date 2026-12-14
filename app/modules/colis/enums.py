import enum


class StatutColis(str, enum.Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    ENSTOCK = "ENSTOCK"
    ENTRANSIT = "ENTRANSIT"
    LIVRE = "LIVRE"


class PrioriteColis(str, enum.Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"