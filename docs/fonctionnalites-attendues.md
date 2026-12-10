# Fonctionnalités attendues

## Objectif du MVP

Permettre à une PME du BTP de créer, affecter, suivre et lever des réserves de chantier depuis une application web installable, avec une traçabilité complète et des rapports partageables.

**Légende MoSCoW :** M = indispensable, S = important, C = souhaitable, W = reporté.

## Gestion de l'organisation et des chantiers

| ID | Fonctionnalité | Priorité |
| --- | --- | --- |
| F01 | Créer, modifier et archiver un chantier | M |
| F02 | Gérer les lots techniques d'un chantier | M |
| F03 | Gérer les entreprises intervenantes et leurs contacts | M |
| F04 | Inviter des utilisateurs et leur attribuer un rôle | M |

Rôles prévus : administrateur, conducteur de travaux, maître d'œuvre / OPC et entreprise intervenante. Une entreprise ne consulte que les réserves qui lui sont affectées.

## Gestion des réserves

| ID | Fonctionnalité | Priorité |
| --- | --- | --- |
| F05 | Créer une réserve sur smartphone ou ordinateur | M |
| F06 | Joindre jusqu'à cinq photos et les compresser automatiquement | M |
| F07 | Saisir description, localisation (bâtiment, niveau, pièce) et priorité | M |
| F08 | Affecter la réserve à une entreprise ou à un responsable | M |
| F09 | Fixer et modifier une échéance | M |
| F10 | Rechercher et filtrer par lot, entreprise, statut et échéance | S |
| F23 | Créer une réserve hors connexion et la synchroniser au retour du réseau | S |

La création sur mobile doit prendre moins de 60 secondes. Les listes de lots, entreprises et localisations courantes doivent être réutilisables.

## Workflow, commentaires et notifications

| ID | Fonctionnalité | Priorité |
| --- | --- | --- |
| F11 | Faire évoluer la réserve selon le workflow défini | M |
| F12 | Valider ou refuser une levée ; le motif de refus est obligatoire | M |
| F13 | Conserver l'historique de chaque action avec auteur et date | M |
| F14 | Commenter une réserve | S |
| F15 | Envoyer des e-mails lors des affectations, relances et échéances dépassées | S |

### Règles du workflow

| Statut | Acteur | Règle principale |
| --- | --- | --- |
| Créée | Émetteur | Photo et lot obligatoires |
| Affectée | Émetteur | Entreprise et échéance obligatoires ; notification |
| En cours de traitement | Entreprise | Prise en charge visible par l'émetteur |
| Levée déclarée | Entreprise | Photo après correction obligatoire |
| Validée | Émetteur | Clôture définitive |
| Annulée | Émetteur | Motif obligatoire (doublon ou erreur) |

Seul l'émetteur (conducteur de travaux ou maître d'œuvre) peut valider une levée. En cas de refus, la réserve retourne à **En cours de traitement**, avec le motif enregistré.

## Reporting

| ID | Fonctionnalité | Priorité |
| --- | --- | --- |
| F16 | Tableau de bord par chantier, lot et entreprise | M |
| F17 | Afficher taux de levée, réserves en retard et délai moyen | S |
| F18 | Générer un rapport PDF avec photos, filtrable par lot ou entreprise | M |
| F19 | Exporter les données au format CSV | C |

Définitions des indicateurs :

- **Taux de levée** : réserves validées / réserves non annulées.
- **Réserves en retard** : échéance dépassée et statut différent de « Validée ».
- **Délai moyen de levée** : date de validation moins date de création.
- **Taux de refus** : levées refusées / levées déclarées.
- **Répartition** : par lot, entreprise, niveau et priorité.

## Fonctions souhaitables

| ID | Fonctionnalité | Priorité |
| --- | --- | --- |
| F20 | Placer une réserve sur un plan | C |
| F21 | Dicter la description d'une réserve | C |
| F22 | Utiliser un assistant IA pour rédiger les observations | C |

La facturation, le pilotage OPC complet, les intégrations ERP/BIM, la signature électronique du PV et les applications natives iOS/Android sont hors périmètre du MVP.

## Exigences non fonctionnelles

- Afficher une liste de 500 réserves en moins de 2 secondes.
- Être installable en PWA et compatible avec les versions récentes d'iOS et Android.
- Viser 99,5 % de disponibilité en heures ouvrées et effectuer des sauvegardes quotidiennes.
- Hacher les mots de passe avec Argon2 ou bcrypt et utiliser des sessions expirantes.
- Cloisonner les données par organisation et les réserves par entreprise.
- Valider les entrées, appliquer les protections OWASP Top 10 et garder les secrets hors du code.
- Stocker les photos hors de la base de données et les servir avec des liens signés à durée limitée.
- Héberger les données dans l'Union européenne, définir une durée de conservation et permettre l'effacement RGPD.
- Conserver un journal des actions non modifiable.
- Automatiser les tests en CI ; viser 70 % de couverture backend.

## Critères de recette

| ID | Scénario | Critère d'acceptation |
| --- | --- | --- |
| R01 | Créer une réserve avec photo sur smartphone | Moins de 60 s ; photo visible sur le web |
| R02 | Affecter à une entreprise | L'entreprise reçoit une notification |
| R03 | Déclarer la levée avec photo | Statut « Levée déclarée » et photo jointe |
| R04 | Refuser puis valider la levée | Motif enregistré et historique complet |
| R05 | Une entreprise tente d'accéder aux réserves d'une autre | Accès refusé |
| R06 | Générer le PDF d'un lot | Rapport complet en moins de 10 s |
| R07 | Créer une réserve hors connexion | Réserve synchronisée au retour du réseau |

## Indicateurs de réussite du MVP

- Création mobile en moins de 60 secondes.
- Plus de 90 % des réserves avec une photo.
- Génération du PDF en moins de 10 secondes.
- Satisfaction des testeurs terrain d'au moins 4/5.

## Point à arbitrer

Le cahier des charges évoque un workflow à « cinq statuts », mais énumère six statuts en comptant **Annulée**. Cette documentation reprend les six états listés ; le périmètre exact devra être confirmé avec le tuteur et les utilisateurs.
