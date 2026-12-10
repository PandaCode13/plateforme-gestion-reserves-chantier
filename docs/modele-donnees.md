# Modèle de données prévisionnel

Le schéma ci-dessous est une proposition logique destinée à guider la conception PostgreSQL. Il devra être validé avec les règles métier et les maquettes avant de devenir le schéma physique définitif.

## Diagramme entité-association

```mermaid
erDiagram
    ORGANISATION ||--o{ UTILISATEUR_ORGANISATION : regroupe
    UTILISATEUR ||--o{ UTILISATEUR_ORGANISATION : appartient
    ORGANISATION ||--o{ CHANTIER : possede
    CHANTIER ||--o{ LOT : contient
    CHANTIER ||--o{ RESERVE : concerne
    ENTREPRISE ||--o{ RESERVE : est_affectee
    LOT ||--o{ RESERVE : classe
    UTILISATEUR ||--o{ RESERVE : emet
    UTILISATEUR ||--o{ RESERVE : est_responsable
    RESERVE ||--o{ PHOTO : contient
    RESERVE ||--o{ COMMENTAIRE : recoit
    RESERVE ||--o{ HISTORIQUE_RESERVE : trace
    UTILISATEUR ||--o{ COMMENTAIRE : redige
    UTILISATEUR ||--o{ HISTORIQUE_RESERVE : effectue
    ORGANISATION ||--o{ ENTREPRISE : reference

    ORGANISATION {
        uuid id PK
        string nom
        datetime created_at
    }
    UTILISATEUR {
        uuid id PK
        string email UK
        string password_hash
        string nom
        string prenom
        boolean actif
    }
    UTILISATEUR_ORGANISATION {
        uuid organisation_id PK, FK
        uuid utilisateur_id PK, FK
        string role
    }
    CHANTIER {
        uuid id PK
        uuid organisation_id FK
        string nom
        string adresse
        string statut
        datetime archived_at
    }
    LOT {
        uuid id PK
        uuid chantier_id FK
        string code
        string nom
    }
    ENTREPRISE {
        uuid id PK
        uuid organisation_id FK
        string nom
        string email_contact
        string telephone
    }
    RESERVE {
        uuid id PK
        uuid chantier_id FK
        uuid lot_id FK
        uuid entreprise_id FK
        uuid emetteur_id FK
        uuid responsable_id FK
        string titre
        text description
        string batiment
        string niveau
        string piece
        string priorite
        string statut
        date echeance
        datetime created_at
        datetime validated_at
    }
    PHOTO {
        uuid id PK
        uuid reserve_id FK
        uuid ajoutee_par_id FK
        string object_key
        string type_photo
        int ordre
        datetime created_at
    }
    COMMENTAIRE {
        uuid id PK
        uuid reserve_id FK
        uuid auteur_id FK
        text contenu
        datetime created_at
    }
    HISTORIQUE_RESERVE {
        uuid id PK
        uuid reserve_id FK
        uuid auteur_id FK
        string action
        string ancien_statut
        string nouveau_statut
        text motif
        datetime created_at
    }
```

## Entités et responsabilités

- **Organisation** : frontière de cloisonnement des données.
- **Utilisateur** : identité de connexion. La relation avec une organisation porte le rôle de l'utilisateur.
- **Chantier** : unité de travail rattachée à une organisation.
- **Lot** : lot technique d'un chantier.
- **Entreprise** : entreprise intervenante connue de l'organisation.
- **Réserve** : élément central, lié à un chantier, un lot, un émetteur, une entreprise affectée et éventuellement un responsable.
- **Photo** : métadonnées et clé d'objet ; le fichier lui-même est stocké dans un stockage objet, pas dans PostgreSQL.
- **Commentaire** : échange lié à une réserve et rédigé par un utilisateur.
- **Historique réserve** : journal des actions et transitions, à traiter comme append-only (pas de modification ou suppression ordinaire).

## Règles d'intégrité à prévoir

1. Chaque requête métier doit être limitée à l'organisation autorisée par l'utilisateur connecté.
2. L'accès d'un utilisateur d'entreprise doit être limité aux réserves affectées à son entreprise.
3. Le chantier référencé par une réserve doit correspondre au chantier de son lot.
4. L'affectation exige une entreprise et une échéance.
5. Une levée déclarée exige une photo après correction.
6. Un refus ou une annulation exige un motif ; l'action et son auteur sont inscrits dans l'historique.
7. Les photos ne contiennent que des métadonnées et une clé de stockage ; l'accès au fichier se fait par URL signée temporaire.
8. Les statuts et priorités doivent être contrôlés par l'application et, si pertinent, par des contraintes de base de données.
9. Les suppressions de données doivent respecter la politique de conservation et les obligations RGPD ; les traces d'audit ne doivent pas être altérables par les utilisateurs ordinaires.

## Décisions restant à confirmer

- Une entreprise est-elle commune à plusieurs organisations ou créée dans chacune d'elles ?
- Un chantier peut-il référencer une entreprise sans qu'elle soit affectée à une réserve ?
- Le responsable d'une réserve est-il toujours un utilisateur interne ?
- Faut-il conserver plusieurs photos « avant » et « après » et les distinguer explicitement ?
- Quel est le processus de suppression/anonymisation au titre du RGPD, notamment pour l'historique ?
- La réserve annulée constitue-t-elle un statut métier distinct ou un événement d'annulation ?
