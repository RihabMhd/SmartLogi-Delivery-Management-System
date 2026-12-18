from app.modules.colis.enums import StatutColis

TRANSITIONS = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.ENSTOCK,
    StatutColis.ENSTOCK: StatutColis.ENTRANSIT,
    StatutColis.ENTRANSIT: StatutColis.LIVRE,
}